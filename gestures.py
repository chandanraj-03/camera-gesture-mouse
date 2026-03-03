from enum import IntEnum


class Gest(IntEnum):
    FIST             = 0
    PINKY            = 1
    RING             = 2
    MID              = 4
    LAST3            = 7
    INDEX            = 8
    FIRST2           = 12
    LAST4            = 15
    THUMB            = 16
    PALM             = 31
    V_GEST           = 33
    TWO_FINGER_CLOSED = 34
    PINCH_MAJOR      = 35
    PINCH_MINOR      = 36
    OK_GEST          = 37
    THREE_FINGER     = 38


class HLabel(IntEnum):
    MINOR = 0  
    MAJOR = 1  


def gest_to_name(val: int) -> str:
    try:
        return Gest(val).name
    except ValueError:
        return f"RAW({val})"
