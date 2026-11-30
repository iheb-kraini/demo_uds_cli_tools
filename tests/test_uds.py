# tests/test_godocan.py
import time
import pytest
from transport.CanTP import CanTransporter
from uds.Uds import Uds
from uds.consts import ResetType
from uds.error import (
    UdsError, SecurityAccessDenied, InvalidKey, ExceededAttempts,
    TimeDelayNotExpired,
)


def key_l1(seed): return bytes(s ^ k for s, k in zip(seed, bytes.fromhex("AABBCCDD")))
def key_l11(seed):
    secret = int.from_bytes(bytes.fromhex("12345678"), "big")
    return ((int.from_bytes(seed, "big") + secret) & 0xFFFFFFFF).to_bytes(4, "big")

@pytest.fixture
def uds():
    t = CanTransporter("vcan0", txid=0x7E0, rxid=0x7E8)
    u = Uds(t, 2.0)
    u.reset(resetType=ResetType.HARD)            # hard reset: default session, security relocked
    time.sleep(0.2)
    return u

# --- default session ---------------------------------------------------

def test_read_plain_dids(uds):
    assert uds.readDid(0xF190) == b"WBA12345678901234"
    assert uds.readDid(0xF18C) == b"ECU001"
    assert uds.readDid(0xF189) == bytes([1, 2, 3])

def test_read_did_not_allowed_in_default_session(uds):
    with pytest.raises(UdsError) as e:       # 0x0100 read needs session 0x03
        uds.readDid(0x0100)
    assert e.value.nrc in (0x31, 0x7F)

def test_secret_did_needs_security(uds):
    with pytest.raises(SecurityAccessDenied):
        uds.readDid(0x0200)

def test_unknown_did(uds):
    with pytest.raises(UdsError) as e:
        uds.readDid(0x9999)
    assert e.value.nrc == 0x31

def test_programming_session_only_from_extended(uds):
    with pytest.raises(UdsError):
        uds.session(0x02)

def test_response_pending(uds):
    # routine_control has response_pending count=1 -> one 0x78 before the answer
    res = uds.core(0x31, bytes([0x01, 0x02, 0x03]))     # start routine 0x0203
    assert res[0] == 0x71

# --- extended session + security --------------------------------------

def test_security_level_1_unlock_and_read_secret(uds):
    uds.session(0x03)
    uds.unlock(0x01, key_l1)
    assert len(uds.readDid(0x0200)) == 8

def test_unlock_not_allowed_in_default_session(uds):
    with pytest.raises(UdsError):            # level 1 needs session 0x03
        uds.unlock(0x01, key_l1)

def test_write_vin_needs_session_and_security(uds):
    new = b"WBA00000000000000"
    with pytest.raises(UdsError):
        uds.core(0x2E, bytes([0xF1, 0x90]) + new)         # default session
    uds.session(0x03)
    with pytest.raises(SecurityAccessDenied):
        uds.core(0x2E, bytes([0xF1, 0x90]) + new)         # not unlocked
    uds.unlock(0x01, key_l1)
    uds.core(0x2E, bytes([0xF1, 0x90]) + new)
    assert uds.readDid(0xF190) == new
    uds.core(0x2E, bytes([0xF1, 0x90]) + b"WBA12345678901234")   # restore

def test_session_change_relocks_security(uds):
    uds.session(0x03)
    uds.unlock(0x01, key_l1)
    uds.session(0x03)                         # re-enter session -> relock
    with pytest.raises(SecurityAccessDenied):
        uds.readDid(0x0200)

def test_programming_level_11(uds):
    uds.session(0x03)
    uds.session(0x02)
    uds.unlock(0x11, key_l11)

def test_s3_timeout_drops_session(uds):
    uds.session(0x03)
    uds.readDid(0x0100)                       # ok in extended
    time.sleep(6)                             # s3_timeout_ms = 5000
    with pytest.raises(UdsError):
        uds.readDid(0x0100)                   # back in default

def test_tester_present_keeps_session(uds):
    uds.session(0x03)
    uds.start_tester_present(interval=2.0)
    try:
        time.sleep(6)
        uds.readDid(0x0100)
    finally:
        uds.stop_tester_present()

# --- DTC ---------------------------------------------------------------

def test_read_dtc_mask_09(uds):
    # 0x010100 status 2F and 0xC10000 status 08 match mask 09; 0x030000 (00) doesn't
    data = uds.readDTC()
    assert bytes([0x01, 0x01, 0x00, 0x2F]) in data
    assert bytes([0xC1, 0x00, 0x00, 0x08]) in data
    assert bytes([0x03, 0x00, 0x00]) not in data

# --- keep these LAST: they change ECU state ---------------------------

def test_clear_dtc(uds):
    uds.clearDtc()
    assert uds.readDTC() == b""               # status_after_clear 0x50 & 0x09 = 0

def test_wrong_key_lockout(uds):
    uds.session(0x03)
    for _ in range(2):
        with pytest.raises(InvalidKey):
            uds.unlock(0x01, lambda seed: b"\x00\x00\x00\x00")
    with pytest.raises(ExceededAttempts):     # 3rd wrong try, max_attempts = 3
        uds.unlock(0x01, lambda seed: b"\x00\x00\x00\x00")
    with pytest.raises(TimeDelayNotExpired):  # lockout_ms = 10000
        uds.unlock(0x01, key_l1)
