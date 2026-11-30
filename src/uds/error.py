# uds/errors.py
from uds.consts import NEGATIVE_RESPONSE


class UdsError(Exception):
    nrc: int = 0x00

    def __init__(self, sid: int, nrc: int):
        self.sid = sid
        self.nrc = nrc
        super().__init__(f"{type(self).__name__}: sid=0x{sid:02X} nrc=0x{nrc:02X}")


class GeneralReject(UdsError): nrc = 0x10
class ServiceNotSupported(UdsError): nrc = 0x11
class SubFunctionNotSupported(UdsError): nrc = 0x12
class IncorrectMessageLength(UdsError): nrc = 0x13
class ResponseTooLong(UdsError): nrc = 0x14
class BusyRepeatRequest(UdsError): nrc = 0x21
class ConditionsNotCorrect(UdsError): nrc = 0x22
class RequestSequenceError(UdsError): nrc = 0x24
class RequestOutOfRange(UdsError): nrc = 0x31
class SecurityAccessDenied(UdsError): nrc = 0x33
class InvalidKey(UdsError): nrc = 0x35
class ExceededAttempts(UdsError): nrc = 0x36
class TimeDelayNotExpired(UdsError): nrc = 0x37
class GeneralProgrammingFailure(UdsError): nrc = 0x72
class SubFunctionNotSupportedInSession(UdsError): nrc = 0x7E
class ServiceNotSupportedInSession(UdsError): nrc = 0x7F
class UnknownNegativeResponse(UdsError): pass

_BY_NRC = {
    c.nrc: c for c in UdsError.__subclasses__() if c is not UnknownNegativeResponse
}

NRC_RESPONSE_PENDING = 0x78


def check_response(res: bytes) -> None:
    """Raise the matching UdsError if res is a negative response."""
    if not res or res[0] != NEGATIVE_RESPONSE:
        return
    if len(res) < 3:
        raise UnknownNegativeResponse(res[1] if len(res) > 1 else 0, 0)
    sid, nrc = res[1], res[2]
    raise _BY_NRC.get(nrc, UnknownNegativeResponse)(sid, nrc)
