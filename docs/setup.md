# Simulated ECU setup

The CLI and integration tests expect an ISO-TP ECU on the SocketCAN interface
`vcan0`. This project uses
[adpego/godocan](https://github.com/adpego/godocan) as the simulator.

## 1. Create a virtual CAN interface

```sh
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

## 2. Start the simulated ECU

```sh
git clone https://github.com/adpego/godocan
cd godocan
make run
```

## 3. Inspect CAN traffic (optional)

```sh
candump vcan0
candump -tz vcan0
```
