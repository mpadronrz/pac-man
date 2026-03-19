from src.models.directions import Direction
from src.models.states import PelletEffect


class Maze:
    """
    Maze class
    Atributes:
        matrix: list[list[int]]
        pellet_maze: list[list[int]]
        remaining_pellets: int
    """
    def __init__(self, matrix: list[list[int]]) -> None:
        self.matrix = matrix
        self.pellet_maze = self._get_pellet_maze()
        self.remaining_pellets = sum(
            1 for row in self.pellet_maze for cell in row if cell != 0
        )

    def _get_pellet_maze(self) -> list[list[int]]:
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
        Removes pellet from pellet_maze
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
        checks if a character can move in a certain direction
        """
        return (self.matrix[pos[1]][pos[0]] & direction.bit) == 0
