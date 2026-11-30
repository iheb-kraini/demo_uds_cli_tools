from cli.commands import Command, commandsMap
from uds.Uds import Uds

def helpHandler(uds: Uds, args: list[str]) -> str:
    width = max(len(name) for name in commandsMap)
    return "\n".join(
        f"  {name:<{width}}  {cmd.description}" for name, cmd in commandsMap.items()
    )
commandsMap["help"] = Command(helpHandler, "show this list")
