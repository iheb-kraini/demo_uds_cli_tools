import can
import isotp
from transport.transport import Transport

class CanTransporter(Transport):
    def __init__(self, channel: str = "vcan0", txid: int = 0x7E0, rxid: int = 0x7E8):

        self.bus = can.Bus(
            interface="socketcan",
            channel=channel
        )

        self.notifier = can.Notifier(self.bus, [])

        self.address = isotp.Address(
            isotp.AddressingMode.Normal_11bits,
            txid=txid,
            rxid=rxid
        )

        self.stack = isotp.NotifierBasedCanStack(
            bus=self.bus,
            notifier=self.notifier,
            address=self.address
        )

        self.stack.start()


    def send(self, data: bytes) -> None:
        self.stack.send(data)


    def recv(self, timeout: float = 2.0) -> bytes:
        response = self.stack.recv(
            block=True,
            timeout=timeout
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
