import pytest

from commands.readDTCHandler import format_dtc, format_dtcs
from uds.dtc import Dtc, describe_dtc, parse_dtcs, status_label, to_obd_code


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (0x010100, "P0101"),
        (0xC10000, "U0100"),
        (0x030000, "P0300"),
        (0x400000, "C0000"),
        (0x800000, "B0000"),
    ],
)
def test_to_obd_code(code, expected):
    assert to_obd_code(code) == expected


def test_to_obd_code_rejects_invalid_value():
    with pytest.raises(ValueError, match="3-byte"):
        to_obd_code(0x1000000)


def test_describe_known_dtc():
    assert describe_dtc(0x010100) == "Mass or Volume Air Flow Circuit Range/Performance"
    assert describe_dtc(0xC10000) == "Lost Communication With ECM/PCM A"


def test_describe_unknown_dtc():
    assert describe_dtc(0x123456) is None


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (0x2F, "sa"),
        (0x09, "sa"),
        (0x01, "a"),
        (0x08, "s"),
        (0x0A, "s"),
        (0x00, ""),
    ],
)
def test_status_label(status, expected):
    assert status_label(status) == expected


def test_status_label_rejects_invalid_value():
    with pytest.raises(ValueError, match="single byte"):
        status_label(0x100)


def test_parse_dtcs():
    records = bytes([0x01, 0x01, 0x00, 0x2F, 0xC1, 0x00, 0x00, 0x08])

    assert parse_dtcs(records) == [
        Dtc(0x010100, 0x2F),
        Dtc(0xC10000, 0x08),
    ]


def test_parse_dtcs_rejects_partial_record():
    with pytest.raises(ValueError, match="4 bytes"):
        parse_dtcs(bytes([0x01, 0x01, 0x00]))


def test_format_known_dtc():
    assert format_dtc(Dtc(0x010100, 0x2F)) == (
        "P0101  Mass or Volume Air Flow Circuit Range/Performance  sa"
    )


def test_format_known_active_dtc():
    assert format_dtc(Dtc(0x010100, 0x01)) == (
        "P0101  Mass or Volume Air Flow Circuit Range/Performance  a"
    )


def test_format_known_saved_dtc():
    assert format_dtc(Dtc(0xC10000, 0x08)) == (
        "U0100  Lost Communication With ECM/PCM A  s"
    )


def test_format_dtc_without_status():
    assert format_dtc(Dtc(0x123456, 0x00)) == "0x123456  unknown DTC"


def test_format_unknown_dtc():
    assert format_dtc(Dtc(0x123456, 0x08)) == "0x123456  unknown DTC  s"


def test_format_dtcs_empty():
    assert format_dtcs([]) == "no DTCs stored"


def test_format_dtcs_indents_entries():
    assert format_dtcs([Dtc(0x123456, 0x08)]) == (
        "DTC list:\n"
        "  code      description  status (s:saved, a:active, sa:both)\n"
        "  0x123456  unknown DTC  s"
    )


def test_format_dtcs_includes_all_rows():
    lines = format_dtcs([Dtc(0x010100, 0x2F), Dtc(0x123456, 0x00)]).splitlines()

    assert lines[0] == "DTC list:"
    assert "P0101" in lines[2]
    assert lines[2].endswith("sa")
    assert lines[3].startswith("  0x123456")
    assert lines[3].endswith("unknown DTC")
