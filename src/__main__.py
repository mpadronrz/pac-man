import sys

import pygame

from src.controllers.main_controller import MainController
from src.models.parser.highscores_validator import HighscoresValidator
from src.models.parser.settings_parser import file_parser, SettingsParser


def main() -> None:
    """Main entry point for the Pac-Man game."""
    settings: SettingsParser = file_parser("config.json")

    highscores = HighscoresValidator(filename=settings.highscore_filename)
    highscores.load_scores()

    main_controller = MainController(
        settings=settings,
        highscores=highscores,
    )
    main_controller.run()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
