


from uds.Uds import Uds


def clearDtcHandler (uds: Uds,args :list[str])-> str:
    uds.clearDtc()
    return "all error have been cleared"





