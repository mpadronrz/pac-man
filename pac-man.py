import sys
import os

try:
    from src.controllers.main_controller import MainController
    from src.models.parser.highscores_validator import HighscoresValidator
    from src.models.parser.settings_parser import file_parser, SettingsParser
    from src.models.game_stats import GameStats

    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
    import pygame  # noqa: E402
except ImportError as e:
    print(e, file=sys.stderr)
    sys.exit(1)


def main() -> None:
    """Main entry point for the Pac-Man game."""

    if len(sys.argv) < 2:
        print("Program must be launched as: python3 pac-man.py <config.json>")
        print("Falling back to default default values")
        sys.argv.append("default_files/default_config.json")
    settings: SettingsParser = file_parser(sys.argv[1])

    highscores = HighscoresValidator(filename=settings.highscore_filename)
    highscores.load_scores()
    game_stats: GameStats = GameStats(settings)

    main_controller = MainController(
        settings=settings, highscores=highscores, game_stats=game_stats
    )
    main_controller.run()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
