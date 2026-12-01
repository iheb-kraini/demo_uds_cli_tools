from uds.Uds import Uds
from uds.dtc import Dtc, describe_dtc, parse_dtcs, status_label, to_obd_code


def readDTCHandler(uds : Uds,args : list[str])-> str :
    records =uds.readDTC()
    return format_dtcs(parse_dtcs(records))


def dtc_fields(d: Dtc) -> tuple[str, str, str]:
    description = describe_dtc(d.code)
    if description:
        code = to_obd_code(d.code)
    else:
        code = f"0x{d.code:06X}"
        description = "unknown DTC"

    return code, description, status_label(d.status)


def format_dtc(d: Dtc) -> str:
    code, description, status = dtc_fields(d)
    line = f"{code}  {description}"
    return f"{line}  {status}" if status else line


def format_dtcs(dtcs: list[Dtc]) -> str:
    if not dtcs:
        return "no DTCs stored"

    rows = [dtc_fields(d) for d in dtcs]
    code_width = max(len("code"), *(len(code) for code, _, _ in rows))
    description_width = max(
        len("description"), *(len(description) for _, description, _ in rows)
    )
    header = (
        f"  {'code':<{code_width}}  {'description':<{description_width}}  "
        "status (s:saved, a:active, sa:both)"
    )
    lines = [header]
    lines.extend(
        f"  {code:<{code_width}}  {description:<{description_width}}  {status}".rstrip()
        for code, description, status in rows
    )
    return "DTC list:\n" + "\n".join(lines)

