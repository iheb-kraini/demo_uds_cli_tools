from collections.abc import Callable
from dataclasses import dataclass

from uds.Uds import Uds


Handler = Callable[[Uds,list[str]], str]

@dataclass
class Command:
    name: str
    arg:list[str]
    # handler : Callable[[list[str]], str]
        
