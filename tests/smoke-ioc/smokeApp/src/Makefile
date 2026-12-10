TOP=../..

include $(TOP)/configure/CONFIG
#----------------------------------------
#  ADD MACRO DEFINITIONS AFTER THIS LINE
#=============================

PROD_IOC = smoke
DBD += smoke.dbd

smoke_DBD += base.dbd
smoke_DBD += asSupport.dbd
# PVAccess server (QSRV2)
smoke_DBD += pvxsIoc.dbd

smoke_LIBS += autosave
smoke_LIBS += pvxsIoc pvxs

smoke_SRCS += smoke_registerRecordDeviceDriver.cpp
smoke_SRCS_DEFAULT += smokeMain.cpp
smoke_SRCS_vxWorks += -nil-

smoke_LIBS += $(EPICS_BASE_IOC_LIBS)

#===========================

include $(TOP)/configure/RULES
#----------------------------------------
#  ADD RULES AFTER THIS LINE
