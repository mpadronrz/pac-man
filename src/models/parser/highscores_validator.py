import sys
import json
from pydantic import BaseModel


class HighscoresValidator(BaseModel):
    pass

    def add_highscore(new_score: tuple[str, int]):
        """
        Adds new highscore to records
        """
        pass

    def overwrite_scores() -> None:
        """
        Writes highscores to file
        """
        pass
