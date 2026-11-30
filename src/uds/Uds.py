from transport import transport
import threading
from uds.consts import NEGATIVE_RESPONSE, ResetType, Sid
from uds.error import NRC_RESPONSE_PENDING, check_response


class Uds :

    def __init__(self,transport : transport.Transport,timeout : float):
        self.transport=transport
        self.timeout =timeout
        self._lock = threading.Lock()
        self._tp_stop = threading.Event()
        self._tp_thread = None
        
    def core(self, sid: int, data: bytes = b"") -> bytes:
            with self._lock:
                self.transport.send(bytes([sid]) + data)
                while True:
                    res = self.transport.recv(timeout=self.timeout)
                    if len(res) >= 3 and res[0] == NEGATIVE_RESPONSE and res[2] == NRC_RESPONSE_PENDING:
                        continue
                    check_response(res)
                    return res

    def reset(self,resetType : ResetType):
        resData = self.core(Sid.ECU_RESET,bytes([resetType]))

    def readDid(self,did : int) -> bytes:
        resData = self.core(Sid.READ_DID, did.to_bytes(2, "big"))
        return resData[3:]

    def readDTC(self) -> bytes :
        resData=self.core(Sid.READ_DTC,bytes([0x02,0x09]))
        return resData[3:]

    def clearDtc(self)-> None:
        resData=self.core(Sid.CLEAR_DTC,bytes([0xFF,0xFF,0xFF]))

    def start_tester_present(self, interval: float = 2.0):
        if self._tp_thread and self._tp_thread.is_alive():
            return
        self._tp_stop.clear()
        def loop():
            while not self._tp_stop.wait(interval):
                with self._lock:
                    self.transport.send(bytes([0x3E, 0x80]))
        self._tp_thread = threading.Thread(target=loop, daemon=True)
        self._tp_thread.start()

    def stop_tester_present(self):
        self._tp_stop.set()
        if self._tp_thread:
            self._tp_thread.join()
    def session(self, session_type: int) -> None:
        # 10 <type>  ->  50 <type> <P2 (2 bytes)> <P2* (2 bytes)>
        self.core(Sid.SESSION_CONTROL, bytes([session_type]))

    def unlock(self, level: int, key_fn) -> None:
        # level is the odd "request seed" sub-function: 0x01, 0x03, 0x05...
        if level % 2 == 0:
            raise ValueError("security level must be odd (seed request)")

        # 27 <level>  ->  67 <level> <seed...>
        seed = self.core(Sid.SECURITY_ACCESS, bytes([level]))[2:]
        if not any(seed):          # all-zero seed = already unlocked
            return

        # 27 <level+1> <key...>  ->  67 <level+1>
        self.core(Sid.SECURITY_ACCESS, bytes([level + 1]) + key_fn(seed))





def key_l1(seed: bytes) -> bytes:           # seed 11 22 33 44 -> key BB 99 FF 99
    secret = bytes.fromhex("AABBCCDD")
    return bytes(s ^ k for s, k in zip(seed, secret))

def key_l11(seed: bytes) -> bytes:          # level 0x11, algorithm "add", random seed
    secret = int.from_bytes(bytes.fromhex("12345678"), "big")
    return ((int.from_bytes(seed, "big") + secret) & 0xFFFFFFFF).to_bytes(4, "big")
