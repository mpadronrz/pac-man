from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional


class ScreenType(Enum):
    """Enumeration of the different screens in the game."""
    TITLE = 1
    GAME = 2
    END = 3


class ScreenController(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def run(self) -> Optional[ScreenType]:
        pass
