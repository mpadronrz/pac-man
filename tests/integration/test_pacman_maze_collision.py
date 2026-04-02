import pytest
from src.models.maze_model import Maze
from src.models.directions import Direction
from pygame.math import Vector2
from src.models.pacman_model import PacMan, CELL_CENTER, CELL_SIZE
import random


class MockMaze:
    def is_traversable(self, cell: tuple[int, int], direction: Direction) -> bool:
        if cell == (2, 0) and direction == Direction.RIGHT:
            return False

        if cell == (0, 0) and direction == Direction.UP:
            return False

        return True


@pytest.fixture
def maze():
    return Maze([[1, 0, 2]])


@pytest.fixture
def pacman(maze):
    p = PacMan(Vector2(CELL_CENTER, CELL_CENTER), Direction.RIGHT)
    return p


def test_pacman_moves_straight(pacman, maze):
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman moves 10 pixels right
    assert pacman.position.x == CELL_CENTER + distance
    assert pacman.position.y == CELL_CENTER
    assert pacman.direction == Direction.RIGHT


def test_pacman_turns_180(pacman, maze):
    pacman.change_direction(Direction.LEFT)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman moves 10 pixels left
    assert pacman.direction == Direction.LEFT
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_CENTER - distance
    assert pacman.position.y == CELL_CENTER


def test_pacman_blocked_at_wall(pacman, maze):
    #place pacman to the cell (2, 0) in the maze
    pacman.position = Vector2(CELL_SIZE * 2 + CELL_CENTER * 1.5, CELL_CENTER)
    pacman.move(maze, dt=1.0)

    #pacman should detect it passed
    assert pacman.position.x == CELL_SIZE  * 2 + CELL_CENTER
    assert pacman.position.y == CELL_CENTER


def test_pacman_turning_correctly(pacman, maze):
    #place pacman just before the cell center
    pacman.position = Vector2(CELL_CENTER - 1, CELL_CENTER)
    pacman.change_direction(Direction.DOWN)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman should move 1 pixel into to the center of the cell and then move down the remaining 9 pixels
    assert pacman.direction == Direction.DOWN
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_CENTER
    assert pacman.position.y == CELL_CENTER + distance - 1


def test_pacman_skips_turn_after_missing_it(pacman, maze):
    #place pacman just after the cell center
    pacman.position = Vector2(CELL_CENTER + 1, CELL_CENTER)
    pacman.change_direction(Direction.DOWN)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman should move right
    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction == Direction.DOWN
    assert pacman.position.x == CELL_CENTER + distance + 1
    assert pacman.position.y == CELL_CENTER

def test_pacman_skip_impossible_turn(pacman, maze):
    #place pacman just before the cell center
    pacman.position = Vector2(CELL_CENTER - 1, CELL_CENTER)
    pacman.change_direction(Direction.UP)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman should move right bc he cant move up
    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction == Direction.UP
    assert pacman.position.x == CELL_CENTER + distance - 1
    assert pacman.position.y == CELL_CENTER

def test_pacman_skip_first_turn_but_executes_second(pacman, maze):
    #place pacman just before the cell center
    pacman.position = Vector2(CELL_CENTER - 1, CELL_CENTER)
    pacman.change_direction(Direction.UP)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman should move right bc he cant move up
    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction == Direction.UP
    assert pacman.position.x == CELL_CENTER + distance - 1
    assert pacman.position.y == CELL_CENTER

    while distance < CELL_SIZE:
        pacman.move(maze, dt=0.1)
        distance += pacman.speed * 0.1


    assert pacman.direction == Direction.UP
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_SIZE + CELL_CENTER
    assert pacman.position.y == CELL_CENTER - (distance - 1 - CELL_SIZE)

def test_pacman_skip_first_turn_and_changes_new_direction(pacman, maze):
    #place pacman just before the cell center
    pacman.position = Vector2(CELL_CENTER - 1, CELL_CENTER)
    pacman.change_direction(Direction.UP)
    pacman.move(maze, dt=0.1)
    distance = pacman.speed * 0.1

    #pacman should move right bc he cant move up
    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction == Direction.UP
    assert pacman.position.x == CELL_CENTER + distance - 1
    assert pacman.position.y == CELL_CENTER

    pacman.change_direction(Direction.DOWN)
    while distance < CELL_SIZE:
        pacman.move(maze, dt=0.1)
        distance += pacman.speed * 0.1

    assert pacman.direction == Direction.DOWN
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_SIZE + CELL_CENTER
    assert pacman.position.y == CELL_CENTER + (distance - 1 - CELL_SIZE)

def test_pacman_blocked_at_wall_after_long_walk(pacman, maze):
    #make pacman move right enough times
    for _ in range(10):
        pacman.move(maze, dt=0.1)

    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_SIZE * 2 + CELL_CENTER
    assert pacman.position.y == CELL_CENTER

def test_pacman_blocked_at_wall_random_dt(pacman, maze):
    target_distance = CELL_SIZE * 2
    aprox_walked_distance = 0

    # move pacman enough times
    while aprox_walked_distance < target_distance + CELL_SIZE:
        dt = random.uniform(0.01, 0.1)
        pacman.move(maze, dt)
        aprox_walked_distance += pacman.speed * dt

    #pacman should have stoped in the middle of cell (2, 0)
    assert pacman.direction == Direction.RIGHT
    assert pacman.new_direction is None
    assert pacman.position.x == CELL_SIZE * 2 + CELL_CENTER
    assert pacman.position.y == CELL_CENTER
