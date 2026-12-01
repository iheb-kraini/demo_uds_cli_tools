from pathlib import Path

import pytest

from demo_uds_tools.config import (
    AppConfig,
    ConfigError,
    apply_overrides,
    load_config,
)

EXAMPLE_CONFIG = Path(__file__).resolve().parents[1] / "uds.example.toml"


def write_config(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "uds.toml"
    path.write_text(content)
    return path


def test_defaults_when_no_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    config = load_config()

    assert config.can.interface == "socketcan"
    assert config.can.channel == "vcan0"
    assert config.can.bitrate is None
    assert config.isotp.txid == 0x7E0
    assert config.isotp.rxid == 0x7E8
    assert config.isotp.addressing_mode == "Normal_11bits"
    assert config.isotp.tx_padding is None
    assert config.uds.timeout == 2.0


def test_example_config_is_valid():
    config = load_config(EXAMPLE_CONFIG)

    assert config.can.interface == "socketcan"
    assert config.can.channel == "vcan0"
    assert config.isotp.tx_padding is None


def test_loads_bitrate_and_padding(tmp_path):
    path = write_config(
        tmp_path,
        """
[can]
interface = "pcan"
channel = "PCAN_USBBUS1"
bitrate = 500000

[isotp]
txid = 0x7E1
rxid = 0x7E9
addressing_mode = "Normal_29bits"
tx_padding = 0xAA

[uds]
timeout = 3.5
""",
    )

    config = load_config(path)

    assert config.can.interface == "pcan"
    assert config.can.bitrate == 500000
    assert config.isotp.txid == 0x7E1
    assert config.isotp.rxid == 0x7E9
    assert config.isotp.addressing_mode == "Normal_29bits"
    assert config.isotp.tx_padding == 0xAA
    assert config.uds.timeout == 3.5


def test_loads_socketcand_options(tmp_path):
    path = write_config(
        tmp_path,
        """
[can]
interface = "socketcand"
channel = "can0"

[can.options]
host = "127.0.0.1"
port = 29536
""",
    )

    config = load_config(path)

    assert config.can.options == {"host": "127.0.0.1", "port": 29536}


def test_apply_overrides():
    config = apply_overrides(
        AppConfig(),
        interface="socketcand",
        channel="can0",
        bitrate=250000,
        txid=0x18DAF110,
        rxid=0x18DA10F1,
        addressing_mode="Normal_29bits",
        tx_padding=0xCC,
        timeout=5.0,
    )

    assert config.can.interface == "socketcand"
    assert config.can.channel == "can0"
    assert config.can.bitrate == 250000
    assert config.isotp.txid == 0x18DAF110
    assert config.isotp.rxid == 0x18DA10F1
    assert config.isotp.addressing_mode == "Normal_29bits"
    assert config.isotp.tx_padding == 0xCC
    assert config.uds.timeout == 5.0


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("[can]\nbitrate = 0\n", "can.bitrate"),
        ("[isotp]\ntx_padding = 0x100\n", "isotp.tx_padding"),
        ("[can]\nunknown = 1\n", "unknown key"),
        ('[can.options]\ninterface = "socketcan"\n', "must not duplicate"),
        ("[uds]\ntimeout = 0\n", "uds.timeout"),
    ],
)
def test_invalid_configs(tmp_path, content, message):
    path = write_config(tmp_path, content)

    with pytest.raises(ConfigError, match=message):
        load_config(path)


def test_explicit_missing_config(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "missing.toml")
