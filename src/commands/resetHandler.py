# <SID> [sub-function] [data...]
# Positive response: the SID + 0x40, then the service-specific data.
#
# Request:   22 F1 90
# Response:  62 F1 90 <VIN bytes>
#
# Negative response: always 3 bytes.
#
# 7F <SID that failed> <NRC>

import uds
from uds.Uds import Uds
from uds.consts import ResetType


def hardResetHandler (usd :Uds,args :list[str])-> str:
    if len (args) ==0 or args[0] not in ["hard","soft"]:
        raise Exception("bad args reset <soft|hard>")
    resetType : ResetType= ResetType.HARD if args[0] == "hard" else ResetType.SOFT
    data = usd.reset(resetType)
    return "Ecu Reset done"

