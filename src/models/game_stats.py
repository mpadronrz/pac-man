from typing import Literal, NamedTuple

from src.models.parser.settings_parser import SettingsParser


class Scores(NamedTuple):
    pellet: int
    superpellet: int
    ghost: int


class GameStats:
    """
    Class to track the current game statistics.

    Attributes:
        score_values: Scores
        score: int
        lives: int
        current_level: int
    """

    def __init__(self, config: SettingsParser) -> None:
        """Initializes stats using configuration data."""
        self.score_values = Scores(
            pellet=config.points_per_pacgum,
            superpellet=config.points_per_super_pacgum,
            ghost=config.points_per_ghost,
        )
        self.score = 0
        self.lives = config.lives
        self.current_level = 1
        self.init_lives = config.lives
        self.max_level = config.levels_quantity

    def lose_life(self) -> bool:
        """
        Subtracts a life and returns if pacman is still alive.

        Returns:
            bool: whether pacman is still alive
        """
        self.lives -= 1
        return self.lives > 0

    def add_score(
        self, score_type: Literal["pellet", "superpellet", "ghost"]
    ) -> None:
        """
        Adds the value of the specified score type to the total score.
        """
        points = getattr(self.score_values, score_type)
        self.score += points

    def next_level(self) -> None:
        """
        Adds one to current level.
        """
        self.current_level += 1

    def reset_stats(self) -> None:
        """
        Reset game stats
        """
        self.score = 0
        self.lives = self.init_lives
        self.current_level = 1
