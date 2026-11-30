from uds.Uds import Uds

SESSIONS = {
    "default": 0x01,
    "programming": 0x02,
    "extended": 0x03,
}

def sessionHandler(uds: Uds, args: list[str]) -> str:
    if len(args) != 1:
        raise ValueError(f"usage: session <{'|'.join(SESSIONS)}>")
    name = args[0].lower()
    if name not in SESSIONS:
        raise ValueError(f"unknown session '{args[0]}', expected one of {list(SESSIONS)}")
    uds.session(SESSIONS[name])
    if SESSIONS[name] == 0x01:
        uds.stop_tester_present()
    else:
        uds.start_tester_present(interval=2.0)   # keep S3 alive
    return f"session {name} (0x{SESSIONS[name]:02X}) active"






