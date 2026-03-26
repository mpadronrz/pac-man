from enum import Enum, auto


class PelletEffect(Enum):
    NONE = auto()
    NORMAL = auto()
    SUPER = auto()
    GAME_OVER = auto()


class EndViewState(Enum):
    """Enumeration of the different views within the end screen."""

    WIN = 1
    LOSE = 2
    ENTER_NAME = 3
