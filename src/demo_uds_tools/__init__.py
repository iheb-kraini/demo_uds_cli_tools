import argparse
from pathlib import Path

from cli.cli import dispatcher, parser
from demo_uds_tools.config import ConfigError, apply_overrides, load_config
from transport.CanTP import CanTransporter
from uds.Uds import Uds


def _int_auto(value: str) -> int:
    return int(value, 0)


def _argument_parser() -> argparse.ArgumentParser:
    argument_parser = argparse.ArgumentParser(
        prog="demo-uds-tools",
        description="Interactive UDS diagnostic client.",
    )
    argument_parser.add_argument(
        "--config",
        type=Path,
        help="TOML config file (default: ./uds.toml if present)",
    )
    argument_parser.add_argument(
        "--interface",
        help="python-can interface, e.g. socketcan or socketcand",
    )
    argument_parser.add_argument(
        "--channel",
        help="CAN channel, e.g. can0 or vcan0",
    )
    argument_parser.add_argument(
        "--bitrate",
        type=_int_auto,
        help="CAN bitrate in bits/s for backends that support it",
    )
    argument_parser.add_argument(
        "--txid",
        type=_int_auto,
        help="ISO-TP TX arbitration ID",
    )
    argument_parser.add_argument(
        "--rxid",
        type=_int_auto,
        help="ISO-TP RX arbitration ID",
    )
    argument_parser.add_argument(
        "--addressing-mode",
        help="ISO-TP addressing mode, e.g. Normal_11bits",
    )
    argument_parser.add_argument(
        "--tx-padding",
        type=_int_auto,
        help="ISO-TP TX padding byte, e.g. 0xCC",
    )
    argument_parser.add_argument(
        "--timeout",
        type=float,
        help="UDS response timeout in seconds",
    )
    return argument_parser


def main() -> None:
    args = _argument_parser().parse_args()

    try:
        config = apply_overrides(
            load_config(args.config),
            interface=args.interface,
            channel=args.channel,
            bitrate=args.bitrate,
            txid=args.txid,
            rxid=args.rxid,
            addressing_mode=args.addressing_mode,
            tx_padding=args.tx_padding,
            timeout=args.timeout,
        )
    except (ConfigError, ValueError) as exc:
        raise SystemExit(f"error: {exc}") from None

    try:
        transporter = CanTransporter(
            channel=config.can.channel,
            txid=config.isotp.txid,
            rxid=config.isotp.rxid,
            interface=config.can.interface,
            bitrate=config.can.bitrate,
            addressing_mode=config.isotp.addressing_mode,
            tx_padding=config.isotp.tx_padding,
            bus_options=config.can.options,
        )
    except Exception as exc:
        raise SystemExit(f"error: could not open CAN interface: {exc}") from None

    uds = Uds(transporter, config.uds.timeout)
    print("Hello from demo-uds-tools!")

    try:
        while True:
            try:
                print("cli>", end="")
                cmd_string = input()
                cmd = parser(cmd_string)
                handler = dispatcher(cmd)
                result = handler(uds, cmd.arg)
                print("cli>", result)
            except Exception as exc:
                print("error :", exc)
    finally:
        transporter.close()
