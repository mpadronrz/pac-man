import os
from enum import Enum
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
from pygame import Vector2  # noqa: E402


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.vec = Vector2(x, y)
        self.bit = self._get_bit(x, y)

    def _get_bit(self, x: int, y: int) -> int:
        bit_map = {
            (0, -1): 1,
            (1, 0):  2,
            (0, 1):  4,
            (-1, 0): 8
        }
        return bit_map[(x, y)]

    @property
    def opposite(self) -> "Direction":
        return Direction(- self.x, - self.y)

    def to_angle(self) -> int:
        angle_map = {
            (1, 0): 0,
            (0, -1): 90,
            (-1, 0): 180,
            (0, 1): 270
        }
        return angle_map[(self.x, self.y)]
