"""Start the IOC without a shell, read a record over PVAccess (QSRV2), check `dbl`, then exit."""

import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
APP = "smoke"
TIMEOUT = 30


def main() -> int:
    exe = TOP / "bin" / os.environ["EPICS_HOST_ARCH"] / (APP + (".exe" if os.name == "nt" else ""))
    prefix = f"test{uuid.uuid4().hex[:8]}:"
    expected = [f"{prefix}{name}" for name in ("Heartbeat", "Version", "CH1:Setpoint", "CH1:Readback", "CH2:Readback")]

    env = os.environ.copy()
    env.update(
        TOP=TOP.as_posix(),
        P=prefix,
        EPICS_PVAS_INTF_ADDR_LIST="127.0.0.1",
        EPICS_PVA_ADDR_LIST="127.0.0.1",
        EPICS_PVA_AUTO_ADDR_LIST="NO",
        EPICS_CAS_INTF_ADDR_LIST="127.0.0.1",
        EPICS_CA_ADDR_LIST="127.0.0.1",
        EPICS_CA_AUTO_ADDR_LIST="NO",
    )
    ioc = subprocess.Popen(
        [str(exe), str(TOP / "tests" / "st-test.cmd")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
    )
    try:
        deadline = time.monotonic() + TIMEOUT
        while True:
            get = subprocess.run(
                ["pvxget", "-w", "2", f"{prefix}Version"], capture_output=True, text=True, env=env
            )
            if get.returncode == 0 and "test" in get.stdout:
                print(get.stdout.strip())
                break
            if ioc.poll() is not None or time.monotonic() > deadline:
                print(f"pvxget {prefix}Version failed:\n{get.stdout}{get.stderr}", file=sys.stderr)
                return 1
            time.sleep(1)
        output, _ = ioc.communicate("dbl\nexit\n", timeout=TIMEOUT)
    finally:
        if ioc.poll() is None:
            ioc.kill()
            ioc.communicate()

    print(output)
    missing = [name for name in expected if name not in output]
    if missing:
        print(f"Missing records in dbl: {', '.join(missing)}", file=sys.stderr)
        return 1
    print("Smoke test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
