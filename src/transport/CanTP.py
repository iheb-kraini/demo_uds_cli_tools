from typing import Any

import can
import isotp

from transport.transport import Transport


class CanTransporter(Transport):
    def __init__(
        self,
        channel: str | int = "vcan0",
        txid: int = 0x7E0,
        rxid: int = 0x7E8,
        *,
        interface: str = "socketcan",
        bitrate: int | None = None,
        addressing_mode: str | isotp.AddressingMode = "Normal_11bits",
        tx_padding: int | None = None,
        bus_options: dict[str, Any] | None = None,
    ):
        if bitrate is not None and bitrate <= 0:
            raise ValueError("bitrate must be positive")
        if tx_padding is not None and not 0 <= tx_padding <= 0xFF:
            raise ValueError("tx_padding must be between 0x00 and 0xFF")

        if isinstance(addressing_mode, str):
            try:
                addressing_mode = getattr(isotp.AddressingMode, addressing_mode)
            except AttributeError as exc:
                choices = ", ".join(mode.name for mode in isotp.AddressingMode)
                raise ValueError(
                    f"unknown ISO-TP addressing mode '{addressing_mode}', "
                    f"expected one of: {choices}"
                ) from exc

        bus_kwargs = dict(bus_options or {})
        if bitrate is not None and interface.lower() != "socketcan":
            bus_kwargs["bitrate"] = bitrate

        self.bus = can.Bus(interface=interface, channel=channel, **bus_kwargs)
        self.notifier = can.Notifier(self.bus, [])

        self.address = isotp.Address(
            addressing_mode,
            txid=txid,
            rxid=rxid,
        )

        params = {"tx_padding": tx_padding} if tx_padding is not None else None
        self.stack = isotp.NotifierBasedCanStack(
            bus=self.bus,
            notifier=self.notifier,
            address=self.address,
            params=params,
        )

        self.stack.start()

    def send(self, data: bytes) -> None:
        self.stack.send(data)

    def recv(self, timeout: float = 2.0) -> bytes:
        response = self.stack.recv(
            block=True,
            timeout=timeout,
        )
        if response is None:
            raise TimeoutError("no ISO-TP response")
        return response

    def close(self) -> None:
        self.stack.stop()
        self.notifier.stop()
        self.bus.shutdown()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
