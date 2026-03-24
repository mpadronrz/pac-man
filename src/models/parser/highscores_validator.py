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
        Reads highscores from the file, ensuring exactly 10 sorted scores.
        Truncates names to a maximum of 3 uppercase characters.
        """
        default_score = ("AAA", 0)
        needs_rewrite = False

        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                raw_scores = data.get("scores", [])
                self.scores = [
                    (str(item[0])[:3].upper(), int(item[1]))
                    for item in raw_scores
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.scores = []
            needs_rewrite = True
        except OSError as e:
            print(f"Error reading {self.filename}: {e}")
            sys.exit(1)

        original_scores = list(self.scores)
        self.scores.sort(key=lambda x: x[1], reverse=True)

        if len(self.scores) < 10:
            padding = 10 - len(self.scores)
            self.scores.extend([default_score] * padding)
            needs_rewrite = True
        elif len(self.scores) > 10:
            self.scores = self.scores[:10]
            needs_rewrite = True

        if self.scores != original_scores:
            needs_rewrite = True

        if needs_rewrite:
            self.overwrite_scores()

    def add_highscore(self, new_score: Tuple[str, int]) -> None:
        """
        Replaces the lowest score if the new one is higher or equal.
        Truncates the provided name to a maximum of 3 characters.
        """
        sanitized_name = str(new_score[0])[:3].upper()
        sanitized_score = (sanitized_name, int(new_score[1]))

        if sanitized_score[1] >= self.scores[-1][1]:
            self.scores[-1] = sanitized_score
            self.scores.sort(key=lambda x: x[1], reverse=True)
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
