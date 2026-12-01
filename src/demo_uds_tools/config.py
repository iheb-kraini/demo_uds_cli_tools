from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path("uds.toml")


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class CanConfig:
    interface: str = "socketcan"
    channel: str | int = "vcan0"
    bitrate: int | None = None
    options: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class IsotpConfig:
    txid: int = 0x7E0
    rxid: int = 0x7E8
    addressing_mode: str = "Normal_11bits"
    tx_padding: int | None = None


@dataclass(frozen=True)
class UdsConfig:
    timeout: float = 2.0


@dataclass(frozen=True)
class AppConfig:
    can: CanConfig = field(default_factory=CanConfig)
    isotp: IsotpConfig = field(default_factory=IsotpConfig)
    uds: UdsConfig = field(default_factory=UdsConfig)


def _section(data: dict[str, Any], name: str) -> dict[str, Any]:
    value = data.get(name, {})
    if not isinstance(value, dict):
        raise ConfigError(f"[{name}] must be a TOML table")
    return value


def _check_keys(section: dict[str, Any], allowed: set[str], where: str) -> None:
    unknown = set(section) - allowed
    if unknown:
        raise ConfigError(f"unknown key(s) in {where}: {', '.join(sorted(unknown))}")


def _integer(
    value: Any,
    name: str,
    *,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigError(f"{name} must be an integer")
    if minimum is not None and value < minimum:
        raise ConfigError(f"{name} must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise ConfigError(f"{name} must be <= {maximum}")
    return value


def _string(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{name} must be a non-empty string")
    return value.strip()


def _channel(value: Any) -> str | int:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ConfigError("can.channel must be a string or integer")
    if isinstance(value, str):
        if not value.strip():
            raise ConfigError("can.channel must not be empty")
        return value.strip()
    return value


def _timeout(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError("uds.timeout must be a number")
    result = float(value)
    if not math.isfinite(result) or result <= 0:
        raise ConfigError("uds.timeout must be a positive finite number")
    return result


def _parse_can(data: dict[str, Any]) -> CanConfig:
    _check_keys(data, {"interface", "channel", "bitrate", "options"}, "[can]")

    options = data.get("options", {})
    if not isinstance(options, dict):
        raise ConfigError("[can.options] must be a TOML table")

    duplicates = set(options) & {"interface", "channel", "bitrate"}
    if duplicates:
        raise ConfigError(
            f"[can.options] must not duplicate [can] key(s): {', '.join(sorted(duplicates))}"
        )

    bitrate = data.get("bitrate")
    if bitrate is not None:
        bitrate = _integer(bitrate, "can.bitrate", minimum=1)

    return CanConfig(
        interface=_string(data.get("interface", "socketcan"), "can.interface").lower(),
        channel=_channel(data.get("channel", "vcan0")),
        bitrate=bitrate,
        options=dict(options),
    )


def _parse_isotp(data: dict[str, Any]) -> IsotpConfig:
    _check_keys(data, {"txid", "rxid", "addressing_mode", "tx_padding"}, "[isotp]")

    tx_padding = data.get("tx_padding")
    if tx_padding is not None:
        tx_padding = _integer(tx_padding, "isotp.tx_padding", minimum=0x00, maximum=0xFF)

    return IsotpConfig(
        txid=_integer(data.get("txid", 0x7E0), "isotp.txid", minimum=0, maximum=0x1FFFFFFF),
        rxid=_integer(data.get("rxid", 0x7E8), "isotp.rxid", minimum=0, maximum=0x1FFFFFFF),
        addressing_mode=_string(
            data.get("addressing_mode", "Normal_11bits"), "isotp.addressing_mode"
        ),
        tx_padding=tx_padding,
    )


def _parse_uds(data: dict[str, Any]) -> UdsConfig:
    _check_keys(data, {"timeout"}, "[uds]")
    return UdsConfig(timeout=_timeout(data.get("timeout", 2.0)))


def _parse(data: dict[str, Any]) -> AppConfig:
    _check_keys(data, {"can", "isotp", "uds"}, "top-level")
    return AppConfig(
        can=_parse_can(_section(data, "can")),
        isotp=_parse_isotp(_section(data, "isotp")),
        uds=_parse_uds(_section(data, "uds")),
    )


def load_config(path: Path | None = None) -> AppConfig:
    if path is None:
        path = DEFAULT_CONFIG_PATH
        if not path.exists():
            return AppConfig()
    elif not path.exists():
        raise ConfigError(f"config file not found: {path}")

    try:
        with path.open("rb") as config_file:
            data = tomllib.load(config_file)
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"invalid TOML in {path}: {exc}") from exc

    return _parse(data)


def apply_overrides(
    config: AppConfig,
    *,
    interface: str | None = None,
    channel: str | int | None = None,
    bitrate: int | None = None,
    txid: int | None = None,
    rxid: int | None = None,
    addressing_mode: str | None = None,
    tx_padding: int | None = None,
    timeout: float | None = None,
) -> AppConfig:
    can = config.can
    isotp = config.isotp
    uds = config.uds

    if interface is not None:
        can = replace(can, interface=_string(interface, "interface").lower())
    if channel is not None:
        can = replace(can, channel=_channel(channel))
    if bitrate is not None:
        can = replace(can, bitrate=_integer(bitrate, "bitrate", minimum=1))
    if txid is not None:
        isotp = replace(
            isotp, txid=_integer(txid, "txid", minimum=0, maximum=0x1FFFFFFF)
        )
    if rxid is not None:
        isotp = replace(
            isotp, rxid=_integer(rxid, "rxid", minimum=0, maximum=0x1FFFFFFF)
        )
    if addressing_mode is not None:
        isotp = replace(isotp, addressing_mode=_string(addressing_mode, "addressing_mode"))
    if tx_padding is not None:
        isotp = replace(
            isotp,
            tx_padding=_integer(tx_padding, "tx_padding", minimum=0x00, maximum=0xFF),
        )
    if timeout is not None:
        uds = replace(uds, timeout=_timeout(timeout))

    return AppConfig(can=can, isotp=isotp, uds=uds)
