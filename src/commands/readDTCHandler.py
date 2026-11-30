from uds.Uds import Uds

from dataclasses import dataclass

@dataclass(frozen=True)
class Dtc:
    code: int      # 3-byte fault code
    status: int    # status byte


def readDTCHandler(uds : Uds,args : list[str])-> str :
    records =uds.readDTC()
    dtcs = [Dtc(int.from_bytes(records[i:i + 3], "big"), records[i + 3])
        for i in range(0, len(records), 4)]
    return format_dtcs(dtcs)
    
def format_dtc(d: Dtc) -> str:
    return f"{d.code:06X}  status 0x{d.status:02X}"

def format_dtcs(dtcs: list[Dtc]) -> str:
    if not dtcs:
        return "no DTCs stored"
    return "dtc list :\n"+"\n".join(format_dtc(d) for d in dtcs)





