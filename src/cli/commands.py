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
    "exit":     Command(exitHandler,       ""),
    "reset":    Command(hardResetHandler,  "<hard|soft>"),
    "vin":      Command(readVin,           ""),
    "listDtc":  Command(readDTCHandler,    ""),
    "clearDtc": Command(clearDtcHandler,   ""),
    "session":  Command(sessionHandler,    "<default|programming|extended>"),
    "security": Command(securityHandler,   "<level>  e.g. 0x01 or 0x11"),
}


def helpHandler(uds: Uds, args: list[str]) -> str:
    width = max(len(name) for name in commandsMap)
    lines = []
    for name, cmd in commandsMap.items():
        suffix = f" {cmd.description}" if cmd.description else ""
        lines.append(f"  {name:<{width}}{suffix}".rstrip())
    return "\n".join(lines)

commandsMap["help"] = Command(helpHandler, "")
