# Used by tests/smoke.py, which sets TOP and P in the environment.
dbLoadDatabase("$(TOP)/dbd/smoke.dbd")
smoke_registerRecordDeviceDriver(pdbbase)

dbLoadRecords("$(TOP)/db/smoke.db", "P=$(P),VERSION=test")
dbLoadRecords("$(TOP)/db/smokeChannels.db", "P=$(P)")

iocInit()
