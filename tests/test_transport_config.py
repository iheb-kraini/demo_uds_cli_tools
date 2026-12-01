import pytest

import transport.CanTP as can_tp


class FakeBus:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def shutdown(self):
        pass


class FakeNotifier:
    def __init__(self, bus, listeners):
        self.bus = bus
        self.listeners = listeners

    def stop(self):
        pass


class FakeStack:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def start(self):
        pass

    def stop(self):
        pass


@pytest.fixture
def captured_can(monkeypatch):
    captured = {}

    def make_bus(**kwargs):
        captured["bus"] = kwargs
        return FakeBus(**kwargs)

    def make_notifier(bus, listeners):
        return FakeNotifier(bus, listeners)

    def make_stack(**kwargs):
        captured["stack"] = kwargs
        return FakeStack(**kwargs)

    monkeypatch.setattr(can_tp.can, "Bus", make_bus)
    monkeypatch.setattr(can_tp.can, "Notifier", make_notifier)
    monkeypatch.setattr(can_tp.isotp, "NotifierBasedCanStack", make_stack)

    return captured


def test_socketcan_skips_bitrate_and_applies_padding(captured_can):
    can_tp.CanTransporter(
        channel="vcan0",
        bitrate=500000,
        tx_padding=0xCC,
    )

    assert "bitrate" not in captured_can["bus"]
    assert captured_can["stack"]["params"] == {"tx_padding": 0xCC}


def test_non_socketcan_forwards_bitrate(captured_can):
    can_tp.CanTransporter(
        interface="pcan",
        channel="PCAN_USBBUS1",
        bitrate=500000,
    )

    assert captured_can["bus"]["bitrate"] == 500000


def test_no_padding_passes_none(captured_can):
    can_tp.CanTransporter()

    assert captured_can["stack"]["params"] is None


def test_invalid_addressing_mode():
    with pytest.raises(ValueError, match="addressing mode"):
        can_tp.CanTransporter(addressing_mode="NotAMode")


def test_invalid_padding():
    with pytest.raises(ValueError, match="tx_padding"):
        can_tp.CanTransporter(tx_padding=0x100)
