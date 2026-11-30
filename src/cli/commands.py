from dataclasses import dataclass
from cli.command import Handler
from commands.switchSessionHandler import sessionHandler
from commands.clearDtc import clearDtcHandler
from commands.readDTCHandler import readDTCHandler
from commands.readVin import readVin
from commands.resetHandler import hardResetHandler
from commands.exitHandler import exitHandler
from commands.securityLevelHandler import securityHandler
from uds.Uds import Uds

@dataclass(frozen=True)
class Command:
    handler: Handler
    description: str

commandsMap: dict[str, Command] = {
    "exit":     Command(exitHandler,       "exit the tool"),
    "reset":    Command(hardResetHandler,  "hard reset the ECU"),
    "vin":      Command(readVin,           "read the VIN (DID 0xF190)"),
    "listDtc":  Command(readDTCHandler,    "list DTCs matching status mask 0x09"),
    "clearDtc": Command(clearDtcHandler,   "clear all DTCs"),
    "session":  Command(sessionHandler,    "session <default|programming|extended>"),
    "security": Command(securityHandler,   "security <level>  e.g. 0x01 or 0x11"),
}


def helpHandler(uds: Uds, args: list[str]) -> str:
    width = max(len(name) for name in commandsMap)
    return "\n".join(
        f"  {name:<{width}}  {cmd.description}" for name, cmd in commandsMap.items()
    )

commandsMap["help"] = Command(helpHandler, "show this list")
