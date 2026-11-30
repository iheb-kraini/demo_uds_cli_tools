from cli.command import Command, Handler
from cli.commands import commandsMap

def parser(cmd : str) -> Command :
    if len (cmd) ==0:
        raise Exception("no command was pasted")
    words = cmd.split(" ")
    return Command(words[0],words[1::])

def dispatcher(cmd :  Command) -> Handler :
    if  cmd.name not in commandsMap :
        raise Exception("unkown commands")
    return commandsMap[cmd.name].handler
