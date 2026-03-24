import pytest
from src.models.maze_model import Maze
from src.models.directions import Direction
from src.models.states import PelletEffect


@pytest.fixture
def matrix():
    return [[0, 0, 15], [15, 15, 6]]


@pytest.fixture
def maze(matrix):
    return Maze(matrix)


@pytest.fixture
def initial_pellets(maze):
    return maze.remaining_pellets


@pytest.mark.parametrize("n", range(16))
def test_maze_traversability(n) -> None:
    matrix = [[n]]  # 11 = 1 + 2 + 8 (solo se puede mover hacia abajo)
    maze = Maze(matrix)
    pos = (0, 0)    
    
    up_wall    = int(not maze.is_traversable(pos, Direction.UP))
    right_wall = int(not maze.is_traversable(pos, Direction.RIGHT))
    down_wall  = int(not maze.is_traversable(pos, Direction.DOWN))
    left_wall  = int(not maze.is_traversable(pos, Direction.LEFT))

    reconstructed_n = (left_wall << 3) | (down_wall << 2) | (right_wall << 1) | (up_wall << 0)
    assert n == reconstructed_n


def test_maze_eating_normal(maze, initial_pellets) -> None:
    effect = maze.eat_pellet((1, 0))
    
    assert effect == PelletEffect.NORMAL
    assert maze.remaining_pellets == initial_pellets - 1
    assert maze.pellet_maze[0][1] == 0


def test_maze_eating_non_pellet(maze, initial_pellets) -> None:
    effect = maze.eat_pellet((0, 1))
    
    assert effect == PelletEffect.NONE
    assert maze.remaining_pellets == initial_pellets
    assert maze.pellet_maze[1][0] == 0


def test_maze_eating_pellet_twice(maze, initial_pellets) -> None:
    effect = maze.eat_pellet((1, 0))
    
    assert effect == PelletEffect.NORMAL
    assert maze.remaining_pellets == initial_pellets - 1
    assert maze.pellet_maze[0][1] == 0

    effect = maze.eat_pellet((1, 0))

    assert effect == PelletEffect.NONE
    assert maze.remaining_pellets == initial_pellets - 1
    assert maze.pellet_maze[0][1] == 0


def test_maze_eating_super_pellet(maze, initial_pellets) -> None:
    effect = maze.eat_pellet((0, 0))
    
    assert effect == PelletEffect.SUPER
    assert maze.remaining_pellets == initial_pellets - 1
    assert maze.pellet_maze[0][0] == 0


def test_maze_eating_all_pellets(maze) -> None:
    effect = maze.eat_pellet((0, 0))

    assert effect == PelletEffect.SUPER

    effect = maze.eat_pellet((1, 0))

    assert effect == PelletEffect.NORMAL

    effect = maze.eat_pellet((2, 1))

    assert effect == PelletEffect.GAME_OVER
    assert maze.remaining_pellets == 0
    assert maze.pellet_maze[0][1] == 0