from uds.Uds import Uds
from uds.consts import Did


def readVin(uds : Uds,args : list[str])-> str:
    vin =uds.readDid(Did.VIN)
    return vin.decode("ascii") 

