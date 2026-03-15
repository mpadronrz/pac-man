import os
from enum import Enum
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
from pygame import Vector2  # noqa: E402


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.vec = Vector2(x, y)

    @property
    def opposite(self) -> "Direction":
        return Direction(- self.x, - self.y)
