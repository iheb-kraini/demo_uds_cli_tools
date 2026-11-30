from uds.Uds import Uds


def _key_l1(seed: bytes) -> bytes:
    return bytes(s ^ k for s, k in zip(seed, bytes.fromhex("AABBCCDD")))

def _key_l11(seed: bytes) -> bytes:
    secret = int.from_bytes(bytes.fromhex("12345678"), "big")
    return ((int.from_bytes(seed, "big") + secret) & 0xFFFFFFFF).to_bytes(4, "big")

KEY_FNS = {
    0x01: _key_l1,
    0x11: _key_l11,
}

def securityHandler(uds: Uds, args: list[str]) -> str:
    if len(args) != 1:
        raise ValueError("usage: security <level>   (e.g. 0x01 or 1)")
    level = int(args[0], 0)          # accepts "1", "0x01", "0x11"
    if level not in KEY_FNS:
        raise ValueError(f"no key function for level 0x{level:02X}, known: {[hex(l) for l in KEY_FNS]}")
    uds.unlock(level, KEY_FNS[level])
    return f"security level 0x{level:02X} unlocked"


