from src.models.directions import Direction
from src.models.states import PelletEffect


class Maze:
    """
    Represents the game's logical maze structure, including walls and pellets.

    Attributes:
        matrix: A 2D list of integers representing the wall bitmasks (0-15).
        pellet_maze: A 2D list indicating pellet locations
            (0: None, 1: Normal, 2: Super).
        remaining_pellets: The total count of uneaten pellets.
    """
    def __init__(self, matrix: list[list[int]]) -> None:
        """
        Initializes the maze with the provided layout matrix.

        Args:
            matrix: A 2D list of integers where 15 represents a solid wall
                block and other numbers represent directional wall bitmasks.
        """
        self.matrix = matrix
        self.pellet_maze = self._get_pellet_maze()
        self.remaining_pellets = sum(
            1 for row in self.pellet_maze for cell in row if cell != 0
        )

    def _get_pellet_maze(self) -> list[list[int]]:
        """
        Generates the initial pellet distribution based on the wall matrix.

        Places normal pellets (1) in all walkable spaces and upgrades the
        walkable corners to super pellets (2).

        Returns:
            A 2D list of integers representing the initial state of the pellets
        """
        rows = len(self.matrix)
        cols = len(self.matrix[0])

        pellets = [[1 if i != 15 else 0 for i in row] for row in self.matrix]

        corners = [(0, 0), (rows - 1, 0), (0, cols - 1), (rows - 1, cols - 1)]
        for r, c in corners:
            if self.matrix[r][c] != 15:
                pellets[r][c] = 2

        return pellets

    def eat_pellet(self, position: tuple[int, int]) -> PelletEffect:
        """
        Attempts to consume a pellet at the given grid position.

        Updates the pellet matrix and remaining pellet count
        if a pellet is eaten.

        Args:
            position: A tuple (column, row) representing the grid
                coordinates (x, y).

        Returns:
            A PelletEffect enum indicating the result of the action
            (NONE, NORMAL, SUPER, or GAME_OVER if it was the last pellet).
        """
        column, row = position
        current_pellet = self.pellet_maze[row][column]
        if current_pellet == 0:
            return PelletEffect.NONE
        self.remaining_pellets -= 1
        self.pellet_maze[row][column] = 0
        if self.remaining_pellets == 0:
            return PelletEffect.GAME_OVER
        if current_pellet == 2:
            return PelletEffect.SUPER
        return PelletEffect.NORMAL

    def is_traversable(
        self, pos: tuple[int, int], direction: Direction
    ) -> bool:
        """
        Checks if an entity can move from a specific cell in a given direction

        Uses bitwise AND operations against the cell's wall mask to determine
        if the path is blocked by a wall in that specific direction.

        Args:
            pos: A tuple (column, row) representing the current
                grid coordinates.
            direction: The Direction enum representing the intended movement.

        Returns:
            True if there is no wall blocking the direction, False otherwise.
        """
        return (self.matrix[pos[1]][pos[0]] & direction.bit) == 0
