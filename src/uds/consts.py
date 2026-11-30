from enum import IntEnum

class Sid(IntEnum):
    SESSION_CONTROL   = 0x10
    ECU_RESET         = 0x11
    CLEAR_DTC         = 0x14
    READ_DTC          = 0x19
    READ_DID          = 0x22
    SECURITY_ACCESS   = 0x27
    TESTER_PRESENT    = 0x3E

class Did(IntEnum):
    VIN = 0xF190

class Nrc(IntEnum):
    SUB_FUNCTION_NOT_SUPPORTED = 0x12
    INCORRECT_LENGTH           = 0x13
    CONDITIONS_NOT_CORRECT     = 0x22
    REQUEST_OUT_OF_RANGE       = 0x31
    SECURITY_ACCESS_DENIED     = 0x33
    INVALID_KEY                = 0x35
    RESPONSE_PENDING           = 0x78

class Session(IntEnum):
    DEFAULT     = 0x01
    PROGRAMMING = 0x02
    EXTENDED    = 0x03

class ResetType(IntEnum):
    HARD = 0x01
    SOFT = 0x03

NEGATIVE_RESPONSE = 0x7F
POSITIVE_OFFSET   = 0x40

