import os
from typing import Optional
from src.models.maze_model import Maze
from src.models.directions import Direction
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
from pygame import Vector2  # noqa: E402


CELL_SIZE = 31
CELL_CENTER = CELL_SIZE // 2


class PacMan:
    """
    Model for pacman player
    Atributes
        position: tuple[int, int]: Pacmans pixel at given time
        powerd_up: bool Indicates if it can eat ghosts
        direction: tuple[int, int]: direction in whihc to move
        new_direction: Optional[tuple[int, int]]: next direction in whihc to move
    """
    def __init__(self, position: Vector2, direction: Direction, maze: Maze, speed: int = 100):
        self.position = position
        self.direction = direction
        self.new_direction: Optional[Direction] = None
        self.maze = maze
        self.powerd_up = False
        self.speed = speed

    @property
    def current_cell(self) -> tuple[int, int]:
        grid_x = int(self.position.x // CELL_SIZE)
        grid_y = int(self.position.y // CELL_SIZE)
        return (grid_x, grid_y)

    @property
    def current_cell_center(self) -> tuple[int, int]:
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

    def add_maze(self, maze: Maze) -> None:
        """
        Inject the maze environment into the entity's context.

        Provides pacman with a reference to the current layout, allowing
        it to perform self-contained wall detection and pathing logic
        without needing to query the GameController for every move.

        Args:
            maze: The Maze object containing the level's data.
        """
        self.maze = maze

    def move(self, dt: float) -> None:
        """
        change pacman's pixels
        """
        movement = self.speed * dt
        if self.new_direction is not None:
            if self.new_direction == self.direction:
                self.new_direction = None

            elif self.new_direction == self.direction.opposite:
                self.direction = self.direction.opposite
                self.new_direction = None

            else:
                vec_to_center = Vector2(self.current_cell_center) - self.position
                distance_to_center = vec_to_center.length()
                is_center_ahead = vec_to_center.dot(self.direction.vec) >= 0

                if self.maze.is_traversable(self.current_cell, self.new_direction):
                    if is_center_ahead and distance_to_center <= movement:
                        self.position = Vector2(self.current_cell_center)
                        movement -= distance_to_center
                        self.direction = self.new_direction
                        self.new_direction = None
        self._move_straight(movement)

    def _move_straight(self, movement: float) -> None:
        if not self.maze.is_traversable(self.current_cell, self.direction):
            vec_to_center = Vector2(self.current_cell_center) - self.position
            distance_to_center = vec_to_center.length()
            is_center_ahead = vec_to_center.dot(self.direction.vec) >= 0
            if distance_to_center <= movement or not is_center_ahead:
                self.position = Vector2(self.current_cell_center)
                return
        self.position += movement * self.direction.vec

    def change_status(self, powerd_up: bool) -> None:
        """
        change pacmans powerd up to true / false
        """
        self.status = powerd_up

    def change_direction(self, new_direction: Direction) -> None:
        """
        sets new direction
        input:
            new_direction:tuple[int, int]: new direction in which pacman moves
        """
        self.new_direction = new_direction
