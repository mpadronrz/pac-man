import os
from typing import Optional
from src.models.maze_model import Maze
from src.models.directions import Direction
from src.constants import CELL_SIZE, CELL_CENTER, PACMAN_SPEED

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
from pygame import Vector2  # noqa: E402


class PacMan:
    """
    Represents the player-controlled Pac-Man entity.

    Handles movement logic, input buffering for smooth cornering,
    and the power-up state for eating ghosts.

    Attributes:
        position: A Vector2 representing Pac-Man's exact pixel coordinates.
        direction: The current Direction enum in which Pac-Man is moving.
        new_direction: An Optional Direction buffering the next user input.
        powered_up: A boolean indicating if Pac-Man can currently eat ghosts.
        speed: A float representing the movement speed in pixels per second.
    """
    def __init__(self, position: Vector2, direction: Direction):
        """
        Initializes Pac-Man with a starting position and orientation.

        Args:
            position: The Vector2 pixel coordinates (x, y).
            direction: The initial Direction enum.
        """
        self.position = position
        self.direction = direction
        self.new_direction: Optional[Direction] = None
        self.powerd_up = False
        self.speed = PACMAN_SPEED

    @property
    def current_cell(self) -> tuple[int, int]:
        """
        Calculates the grid coordinates based on the current pixel position.

        Returns:
            A tuple (column, row) representing the grid cell (x, y).
        """
        grid_x = int(self.position.x // CELL_SIZE)
        grid_y = int(self.position.y // CELL_SIZE)
        return (grid_x, grid_y)

    @property
    def current_cell_center(self) -> tuple[int, int]:
        """
        Calculates the exact pixel coordinates of the current cell's center.

        Returns:
            A tuple (x, y) representing the center pixel of the current cell.
        """
        grid_x, grid_y = self.current_cell
        center_x = (grid_x * CELL_SIZE) + CELL_CENTER
        center_y = (grid_y * CELL_SIZE) + CELL_CENTER
        return (center_x, center_y)

    def spawn_at(
        self, position: Vector2, direction: Direction = Direction.RIGHT
    ) -> None:
        """
        Teleport the entity to a specific coordinate and reset its orientation.

        Used during level initialization or after a life is lost to place the
        entity at a valid starting node. This also clears any buffered
        input (new_direction) to ensure a clean state.

        Args:
            position: The Vector2 coordinates (x, y) for the spawn point.
            direction: The initial Direction the entity should face.
                Defaults to Direction.RIGHT.
        """
        self.position = position
        self.direction = direction
        self.new_direction = None

    def move(self, maze: Maze, dt: float) -> None:
        """
        Updates Pac-Man's pixel position based on speed and delta time.

        Handles the logic for buffered turns, ensuring Pac-Man smoothly
        snaps to the cell center when turning into a new corridor.

        Args:
            maze: The current Maze instance for collision detection.
            dt: Delta time since the last frame.
        """
        movement = self.speed * dt
        if self.new_direction is not None:
            if self.new_direction == self.direction:
                self.new_direction = None

            elif self.new_direction == self.direction.opposite:
                self.direction = self.direction.opposite
                self.new_direction = None

            else:
                vec_to_center = (
                    Vector2(self.current_cell_center) - self.position
                )
                distance_to_center = vec_to_center.length()
                is_center_ahead = vec_to_center.dot(self.direction.vec) >= 0

                if maze.is_traversable(self.current_cell, self.new_direction):
                    if is_center_ahead and distance_to_center <= movement:
                        self.position = Vector2(self.current_cell_center)
                        movement -= distance_to_center
                        self.direction = self.new_direction
                        self.new_direction = None
        self._move_straight(maze, movement)

    def _move_straight(self, maze: Maze, movement: float) -> None:
        """
        Moves Pac-Man forward, stopping at the cell center if a wall is ahead.

        Args:
            maze: The current Maze instance.
            movement: The amount of pixels to move in the current frame.
        """
        if not maze.is_traversable(self.current_cell, self.direction):
            vec_to_center = Vector2(self.current_cell_center) - self.position
            distance_to_center = vec_to_center.length()
            is_center_ahead = vec_to_center.dot(self.direction.vec) >= 0
            if distance_to_center <= movement or not is_center_ahead:
                self.position = Vector2(self.current_cell_center)
                return
        self.position += movement * self.direction.vec

    def change_status(self, powerd_up: bool) -> None:
        """Updates Pac-Man's vulnerability status.

        Args:
            powered_up: True if Pac-Man can eat ghosts, False otherwise.
        """
        self.status = powerd_up

    def change_direction(self, new_direction: Direction) -> None:
        """Buffers a new direction input from the user.

        Args:
            new_direction: The intended Direction enum requested by the player.
        """
        self.new_direction = new_direction
