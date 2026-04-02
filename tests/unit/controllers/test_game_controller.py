import pytest
from unittest.mock import MagicMock, patch
import pygame

from src.controllers.game_controller import GameController
from src.models.game_stats import Scores
from src.models import PelletEffect, Direction
from src.controllers.screen_controller import ScreenType


class MockGhost:
    """A 'Dumb' Ghost for testing Controller logic without AI."""
    def __init__(self):
        self.position = pygame.Vector2(0, 0)
        self.vulnerable = False
        self.state = "CHASE"
        self.is_dead = False

    def move(self, maze, dt, pacman_cell, pacman_direction):
        """The controller calls this, but the mock stays still."""
        pass

    def respawn(self):
        """Placeholder for the controller to call."""
        pass

    def change_status(vulnerable: bool) -> None:
        """
        change pacmans powerd up to true / false
        """
        pass


class MockMazeGenerator:
    """A fast, non-algorithmic version of MazeGenerator for testing."""
    def __init__(self, size: tuple[int, int], custom_maze: list[list[int]] = None):
        rows, cols = size
        self.maze = [[0 for _ in range(cols)] for _ in range(rows)]


# --- FIXTURES ---


@pytest.fixture
def mock_renderer():
    return MagicMock()


@pytest.fixture
def mock_settings():
    settings = MagicMock()
    settings.width = 20
    settings.height = 20
    settings.level_max_time = 100.0
    return settings


@pytest.fixture
def mock_stats():
    stats = MagicMock()
    stats.score = 0
    stats.lives = 3
    stats.current_level = 1
    stats.init_lives = 3
    stats.max_level = 3
    stats.score_values = Scores(
        pellet=10,
        superpellet=20,
        ghost=40
    )
    return stats


@pytest.fixture
def controller(mock_renderer, mock_settings, mock_stats):
    with patch('src.controllers.game_controller.MazeGenerator', return_value=MockMazeGenerator((20, 20))), \
         patch('src.controllers.game_controller.Blinky', return_value=MockGhost()), \
         patch('src.controllers.game_controller.Inky', return_value=MockGhost()), \
         patch('src.controllers.game_controller.Pynky', return_value=MockGhost()), \
         patch('src.controllers.game_controller.Clyde', return_value=MockGhost()):
        ctrl = GameController(mock_renderer, mock_settings, mock_stats)
        ctrl.ghosts = (MockGhost(), MockGhost(), MockGhost(), MockGhost())
        return ctrl


# --- THE TESTS ---


def test_huge_movement(controller):
    """Verify that a lag spike (0.5s) only moves Pacman by the 0.1s limit."""
    controller.pacman.direction = Direction.RIGHT
    start_x, start_y = controller.pacman.position

    controller.run(0.5, [])

    moved_distance_x = controller.pacman.position.x - start_x
    moved_distance_y = controller.pacman.position.y - start_y
    assert moved_distance_x == pytest.approx(controller.pacman.speed * 0.1)
    assert moved_distance_y == pytest.approx(0.0)


def test_manual_ghost_collision(controller):
    """Test death by manually placing a ghost on top of Pacman."""
    controller.pacman.position = pygame.Vector2(100, 100)

    controller.ghosts[0].position = pygame.Vector2(115, 100)
    controller.ghosts[0].vulnerable = False

    result = controller.run(0.1, [])
    controller.game_stats.lose_life.assert_called_once()
    assert result == None


def test_near_miss_no_collision(controller):
    """Verify that being 13px away does NOT trigger a death."""
    controller.pacman.position = pygame.Vector2(100, 100)

    controller.ghosts[0].position = pygame.Vector2(113, 100)

    result = controller._handle_collision()
    controller.game_stats.lose_life.assert_not_called()
    assert result is None


def test_eating_vulnerable_ghost(controller, mock_stats):
    """Test that colliding with a vulnerable ghost grants points and respawns ghost."""
    controller.pacman.position = pygame.Vector2(100, 100)

    target_ghost = controller.ghosts[0]
    target_ghost.position = pygame.Vector2(100, 100)
    target_ghost.vulnerable = True

    target_ghost.respawn = MagicMock()

    controller._handle_collision()

    mock_stats.add_score.assert_called_with("ghost")
    target_ghost.respawn.assert_called_once()
    controller.game_stats.lose_life.assert_not_called()


def test_pause_stops_movement(controller):
    """Verify that while paused, Pacman does not change position."""
    controller.pause = True
    start_pos = pygame.Vector2(controller.pacman.position)

    controller.run(0.1, [])

    assert controller.pacman.position == start_pos


def test_super_pellet_timer_expiry(controller):
    """Test that the power-up timer correctly expires and resets ghost states."""
    controller.power_up_timer = 0.05
    controller._change_state = MagicMock()

    controller.run(0.06, [])

    assert controller.power_up_timer is None
    controller._change_state.assert_called_with(False)
