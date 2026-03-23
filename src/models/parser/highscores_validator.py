import json
import sys
from typing import List, Tuple

from pydantic import BaseModel


class HighscoresValidator(BaseModel):
    """Data model and manager for game highscores."""

    filename: str
    scores: List[Tuple[str, int]] = []

    def load_scores(self) -> None:
        """
        Reads highscores from the file.
        If invalid or incomplete, fills with defaults and overwrites.
        """
        default_score = ("AAA", 0)
        needs_rewrite = False

        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.scores = [
                    (item[0], item[1]) for item in data.get("scores", [])
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.scores = []
            needs_rewrite = True
        except OSError as e:
            print(f"Error reading {self.filename}: {e}")
            sys.exit(1)

        if len(self.scores) < 10:
            self.scores.extend([default_score] * (10 - len(self.scores)))
            needs_rewrite = True
        elif len(self.scores) > 10:
            self.scores = self.scores[:10]
            needs_rewrite = True

        if needs_rewrite:
            self.overwrite_scores()

    def add_highscore(self, new_score: Tuple[str, int]) -> None:
        """
        Verifies if the new score qualifies for the top 10.
        If it does, updates the list and writes to the file.
        """
        is_top_10 = len(self.scores) < 10
        is_better = (
            len(self.scores) == 10 and new_score[1] > self.scores[-1][1]
        )

        if is_top_10 or is_better:
            self.scores.append(new_score)
            self.scores.sort(key=lambda x: x[1], reverse=True)
            self.scores = self.scores[:10]
            self.overwrite_scores()

    def overwrite_scores(self) -> None:
        """
        Writes the current highscores to the file in JSON format.
        """
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump({"scores": self.scores}, f, indent=4)
        except OSError as e:
            print(f"Error writing to {self.filename}: {e}")
            sys.exit(1)
