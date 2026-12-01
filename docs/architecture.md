# Architecture

This project separates the UDS application protocol from CAN framing and from
ISO-TP segmentation. That separation is what makes the diagnostic logic easy to
follow and possible to reuse with a different transport.

## Layers

```text
CLI parser and command registry
src/cli/
        |
        v
command handlers
src/commands/
        |
        v
UDS client
src/uds/Uds.py
        |
        v
Transport abstraction
src/transport/transport.py
        |
        v
SocketCAN / ISO-TP adapter
src/transport/CanTP.py
        |
        v
CAN frames on vcan0
```

### Command handlers

The handlers in `src/commands/` are the application layer. They translate a
user command into calls on the `Uds` object, for example:

- `readVin` calls `uds.readDid(Did.VIN)`
- `switchSessionHandler` calls `uds.session(...)`
- `securityLevelHandler` calls `uds.unlock(...)`
- `readDTCHandler` uses `src/uds/dtc.py` to decode standard DTC codes and
  active/saved state

Handlers do not know whether the request travels over CAN, Ethernet, or a test
stub. They only depend on the UDS client.

The command registry in `src/cli/commands.py` maps command names to handlers.
The parser and dispatcher in `src/cli/` do not contain protocol or transport
logic either.

### UDS client

`src/uds/Uds.py` implements the diagnostic services used by this tool. It is
responsible for:

- building UDS request bytes, such as `22 F1 90` for a VIN read
- checking positive and negative responses
- raising the matching error for a negative response code
- handling response-pending (`0x78`)
- applying the request timeout
- serializing requests with a lock
- managing session, security access, and tester-present behavior

The UDS client knows about ISO 14229 service semantics, but it does not know
about CAN arbitration IDs, ISO-TP flow control, or CAN frame layout. Its
constructor accepts any `Transport` implementation.

### Transport abstraction

`src/transport/transport.py` defines the seam between the UDS protocol and the
physical link:

```python
class Transport(ABC):
    def send(self, data: bytes) -> None: ...
    def recv(self, timeout: float) -> bytes: ...
    def close(self) -> None: ...
```

The important part is the contract: `recv` returns **one complete diagnostic
message**, not a raw CAN frame. The transport implementation is responsible for
whatever framing, segmentation, and reassembly its device needs. It must also
raise `TimeoutError` when no response arrives within the requested timeout and
release its resources in `close()`.

### SocketCAN / ISO-TP adapter

`src/transport/CanTP.py` is the only layer that knows about CAN interfaces and
ISO-TP. It combines two lower-level concerns into one `Transport`:

- `python-can` provides the bus, interface, bitrate, and backend options
- `can-isotp` provides the ISO-TP stack, including segmentation, reassembly,
  flow control, addressing, padding, and the TX/RX diagnostic IDs

Classic CAN frames carry only a small amount of data, while a UDS response can
be much longer. ISO-TP splits a long message into CAN frames and reassembles the
response before `CanTransporter.recv()` returns it. As a result, `Uds` never sees
ISO-TP PCI bytes or individual CAN frames.

This boundary is visible in the imports: only `src/transport/CanTP.py` imports
`can` and `isotp`. `src/uds/Uds.py` imports the abstract transport and UDS
modules only. Configuration is loaded as plain TOML data without importing
either library.

### Entrypoint

`src/demo_uds_tools/__init__.py` loads the configuration and performs the
wiring:

```python
config = load_config()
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
uds = Uds(transporter, config.uds.timeout)
```

It chooses the concrete transport and injects it into the UDS client. The
handlers and command registry receive the resulting `Uds` object and remain
independent of the transport choice.

## Why this works for SocketCAN

SocketCAN gives the program CAN frames. UDS expects complete diagnostic
messages. ISO-TP sits between those two views and performs segmentation and
reassembly. `CanTransporter` adapts that combination to the project's
`Transport` interface.

Because the UDS client only calls `send()` and `recv()`, it does not need to
change when the underlying CAN interface, addressing mode, or ISO-TP stack
changes. Those details stay inside the transport adapter.

## Replacing the transport

To use another device or link, implement the same three-method contract and
pass the new object to `Uds`:

```python
class MyTransport(Transport):
    def send(self, data: bytes) -> None:
        ...

    def recv(self, timeout: float) -> bytes:
        ...

    def close(self) -> None:
        ...

uds = Uds(MyTransport(), timeout=2.0)
```

Examples of possible adapters:

- DoIP over Ethernet: the adapter handles TCP and DoIP message headers
- CAN FD: the adapter uses an appropriate ISO-TP configuration
- serial or USB diagnostic hardware: the adapter handles device framing
- an in-memory fake: the adapter implements the ECU side directly for fast tests

In each case, the command handlers, command registry, and UDS service methods
remain unchanged. The replacement transport must preserve the message-level
contract and must perform any segmentation required by its own link.

## Example flow: reading the VIN

1. The `vin` handler calls `uds.readDid(Did.VIN)`.
2. `Uds.readDid` calls `core(0x22, b"\xF1\x90")`.
3. `core` sends the complete request `22 F1 90` through `Transport.send`.
4. `CanTransporter` passes the message to the ISO-TP stack, which segments it
   into CAN frames and transmits them on `vcan0`.
5. The simulated ECU answers with `62 F1 90 ...`.
6. The ISO-TP stack reassembles the response and `Transport.recv` returns the
   complete message.
7. `Uds.core` validates the response, and `readDid` removes the first three
   bytes.
8. The handler decodes the remaining bytes as ASCII and returns the VIN.

## Boundaries and limitations

The abstraction is intentionally focused:

- The transport contract is message-oriented, not frame-oriented. A new
  transport cannot simply expose raw CAN frames without handling segmentation.
- `Uds` still owns UDS-level concerns such as timeouts, negative response
  codes, sessions, security access, and tester-present timing.
- `CanTransporter` still owns link-level concerns such as the CAN interface,
  channel, bitrate, diagnostic IDs, ISO-TP addressing, and padding.
- This is a small demonstration client, not a complete ISO 14229 stack.

Those boundaries are deliberate: protocol logic stays in `uds`, device details
stay in `transport`, and command behavior stays in `commands`.
