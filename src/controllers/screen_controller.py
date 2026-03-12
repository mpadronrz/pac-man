from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional


class ScreenType(Enum):
    pass



class ScreenController(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def run(self) -> Optional[ScreenType]:
        pass
