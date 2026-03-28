from enum import Enum, auto


class PelletEffect(Enum):
    NONE = auto()
    NORMAL = auto()
    SUPER = auto()
    GAME_OVER = auto()


class EndViewState(Enum):
    """Enumeration of the different views within the end screen."""

    WIN = auto()
    LOSE = auto()
    ENTER_NAME = auto()


class AssetType(Enum):
    """Enumeration of all available game assets."""

    PACMAN_OPENED = auto()
    PACMAN_CLOSED = auto()
    BLINKY_LEFT = auto()
    BLINKY_RIGHT = auto()
    PINKY_LEFT = auto()
    PINKY_RIGHT = auto()
    INKY_LEFT = auto()
    INKY_RIGHT = auto()
    CLYDE_LEFT = auto()
    CLYDE_RIGHT = auto()
    FRIGHTENED_GHOST = auto()
