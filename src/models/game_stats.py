from typing import NamedTuple, Literal


class Scores(NamedTuple):
    pellet: int
    superpellet: int
    ghost: int


class GameStats:
    """
    class to get
    Atributes:
        score_values: Scores
        score: int
        lives: int
        current_level: int
    """

    def __init__(self):
        self.score_values = Scores(5, 10, 20)

    def lose_life(self) -> bool:
        """
        Substracts a life and returns if pacman is still alive
        Returns:
            bool: whether pacman is still alive
        """
        pass

    def add_score(
        self, score_type: Literal["pellet", "superpellet", "ghost"]
    ) -> None:
        """
        Adds the value of the specified score type to the total score.
        """
        points = getattr(self.score_values, score_type)
        self.score += points

    def next_level() -> None:
        """
        Adds one to current level
        """
        pass
