# demo-uds-tools

A small interactive UDS (Unified Diagnostic Services) client for Linux
SocketCAN. It talks ISO-TP to a simulated ECU using
[`python-can`](https://pypi.org/project/python-can/) and
[`can-isotp`](https://pypi.org/project/can-isotp/).

## Requirements

- Linux with SocketCAN support
- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A simulated ECU on `vcan0` (see [docs/setup.md](docs/setup.md))

## Setup

```sh
uv sync
```

## Configuration

By default the tool uses `vcan0` with TX ID `0x7E0` and RX ID `0x7E8`. To
customize the transport, copy the example config:

```sh
cp uds.example.toml uds.toml
```

The tool loads `uds.toml` from the current directory if it exists. You can also
pass another file or override individual values:

```sh
uv run demo-uds-tools --config path/to/uds.toml
uv run demo-uds-tools --interface socketcan --channel can0
uv run demo-uds-tools --txid 0x7E0 --rxid 0x7E8 --tx-padding 0xCC
```

Example real CAN configuration:

```toml
[can]
interface = "socketcan"
channel = "can0"

[isotp]
txid = 0x7E0
rxid = 0x7E8
addressing_mode = "Normal_11bits"
tx_padding = 0xCC
```

SocketCAN does not configure the bitrate through `python-can`. Set it at the OS
level before starting the tool:

```sh
sudo ip link set can0 up type can bitrate 500000
```

For python-can backends that accept `bitrate` directly, set `bitrate` under
`[can]`. It is forwarded to `can.Bus` for non-SocketCAN interfaces.

For a remote socketcand server:

```toml
[can]
interface = "socketcand"
channel = "can0"

[can.options]
host = "127.0.0.1"
port = 29536
```

ISO-TP padding is controlled by `[isotp] tx_padding`, from `0x00` to `0xFF`.
Omit it to disable padding. See [uds.example.toml](uds.example.toml) for the
full example.

## Run

```sh
uv run demo-uds-tools
```

The tool connects to `vcan0` with TX ID `0x7E0` and RX ID `0x7E8`, then starts
an interactive `cli>` prompt.

## Architecture

Command handlers call a UDS client, which talks to an abstract transport. The
SocketCAN and ISO-TP details live only in the transport adapter, so the UDS
logic can be moved to another device by replacing the transport.

See [docs/architecture.md](docs/architecture.md) for the layer responsibilities,
the message-boundary contract, and a porting example.

## Commands

| Command | Description |
| --- | --- |
| `help` | Show available commands |
| `exit` | Exit the tool |
| `reset hard` | Hard-reset the ECU |
| `reset soft` | Soft-reset the ECU |
| `vin` | Read the VIN (DID `0xF190`) |
| `listDtc` | List DTCs with standard code, description, and active/saved state |
| `clearDtc` | Clear all DTCs |
| `session default` | Enter the default session |
| `session programming` | Enter the programming session |
| `session extended` | Enter the extended session |
| `security 0x01` | Unlock security level 1 |
| `security 0x11` | Unlock security level 0x11 |

`listDtc` reads DTCs matching status mask `0x09`, then decodes common SAE J2012
codes into readable `P/C/B/U` values and descriptions. Codes without a built-in
description are shown as raw `0x......` values. The status suffix is `a` for
active, `s` for saved, and `sa` for both; it is omitted when neither applies.

Security levels `0x01` and `0x11` have simulator-specific key functions.

## Tests

The tests are integration tests against a live godocan simulator on `vcan0`.
Start the simulator first using [docs/setup.md](docs/setup.md), then run:

```sh
uv run pytest
```

Run a single test with:

```sh
uv run pytest tests/test_uds.py::test_read_plain_dids
```

The suite mutates ECU state and is order-sensitive; run the whole file rather
than isolated tests. It is also slow in places (S3 timeout and security
lockout). Collection works without hardware:

```sh
uv run pytest --collect-only
```

## Project layout

- `src/demo_uds_tools/` — console entrypoint, configuration, and REPL loop
- `src/cli/` — parser, dispatcher, and command registry
- `src/commands/` — individual command handlers
- `src/transport/` — SocketCAN/ISO-TP transport
- `src/uds/` — UDS client, constants, and NRC errors
- `tests/` — integration tests against the simulated ECU
- `docs/` — architecture and simulator setup notes

## License

MIT
