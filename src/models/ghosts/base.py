from abc import ABC, abstractmethod

from src.constants import CELL_CENTER, CELL_SIZE
from src.models.directions import Direction
from src.models.maze_model import Maze
from src.models.states import AssetType
from src.constants import GHOST_SPEED

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
from pygame import Vector2  # noqa: E402


class Ghost(ABC):
    """
    Abstract base class for all ghosts in the game.
    """

    def __init__(
        self,
        position: Vector2
    ) -> None:
        """Initialize the ghost with position, direction and speed."""
        self.position = position
        self.init_position = position
        self.direction = Direction.RIGHT
        self.vulnerable = False
        self.speed = GHOST_SPEED
        self.current_asset = AssetType.BLINKY_LEFT
        self.assets = (AssetType.BLINKY_LEFT, AssetType.BLINKY_RIGHT)

    @property
    def current_cell(self) -> tuple[int, int]:
        """Get the current grid coordinates based on pixel position."""
        grid_x = int(self.position.x // CELL_SIZE)
        grid_y = int(self.position.y // CELL_SIZE)
        return (grid_x, grid_y)

    @property
    def current_cell_center(self) -> tuple[int, int]:
        """Get the pixel coordinates of the current cell's center."""
        grid_x, grid_y = self.current_cell
        center_x = (grid_x * CELL_SIZE) + CELL_CENTER
        center_y = (grid_y * CELL_SIZE) + CELL_CENTER
        return (center_x, center_y)

    @abstractmethod
    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculate the target grid cell to reach."""
        pass

    def move(
        self,
        maze: Maze,
        dt: float,
        pacman_cell: tuple[int, int],
        pacman_dir: Direction,
    ) -> None:
        """Update the ghost's position and direction."""
        movement = self.speed * dt

        vec_to_center = Vector2(self.current_cell_center) - self.position
        distance_to_center = vec_to_center.length()
        is_center_ahead = vec_to_center.dot(self.direction.vec) >= 0

        if is_center_ahead and distance_to_center <= movement:
            self.position = Vector2(self.current_cell_center)
            movement -= distance_to_center

            if self.vulnerable is False:
                target = self.get_target_cell(pacman_cell, pacman_dir)
            else:
                target = (int(self.init_position.x), int(self.init_position.y))
            self.direction = self._choose_next_direction(maze, target)
            if self.direction == Direction.RIGHT:
                self.current_asset = self.assets[1]
            elif self.direction == Direction.LEFT:
                self.current_asset = self.assets[0]

        self.position += movement * self.direction.vec

    @staticmethod
    def get_distance(
        pos1: tuple[int, int], pos2: tuple[int, int]
    ) -> float:
        """Calculates squared Euclidean distance between two points."""
        return float((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2)

    def _choose_next_direction(
        self, maze: Maze, target_cell: tuple[int, int]
    ) -> Direction:
        """Determine the next valid direction towards the target."""
        tie_break_order = [
            Direction.UP,
            Direction.LEFT,
            Direction.DOWN,
            Direction.RIGHT,
        ]

        opposite_dir = self.direction.opposite
        forward_dirs = [d for d in tie_break_order if d != opposite_dir]

        def distance_key(d: Direction) -> float:
            next_pos = (
                self.current_cell[0] + d.x,
                self.current_cell[1] + d.y,
            )
            return self.get_distance(next_pos, target_cell)

        forward_dirs.sort(key=distance_key)
        prioritized_dirs = forward_dirs + [opposite_dir]

        for dir in prioritized_dirs:
            if maze.is_traversable(self.current_cell, dir):
                return dir

        return opposite_dir

    def respawn(self) -> None:
        """Teleport the ghost to the initial position."""
        self.position = Vector2(self.init_position)
        self.direction = Direction.RIGHT
        self.vulnerable = False

    def change_status(self, vulnerable: bool) -> None:
        """Update the ghost's vulnerable state."""
        self.vulnerable = vulnerable
