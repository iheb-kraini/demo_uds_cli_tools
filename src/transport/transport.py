from abc import ABC, abstractmethod

class Transport(ABC):
    @abstractmethod
    def send(self, data: bytes) -> None:
        """send packets"""

    @abstractmethod
    def recv(self, timeout: float) -> bytes:
        """recive packets"""
    @abstractmethod
    def close(self) -> None:
        """clear memory must call to prevent memory leak"""
