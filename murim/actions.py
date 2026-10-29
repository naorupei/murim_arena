from enum import Enum, auto


class Action(Enum):
    LEFT = auto()
    RIGHT = auto()
    JUMP = auto()
    ATTACK = auto()   # unused until M2
    BLOCK = auto()    # unused until M2