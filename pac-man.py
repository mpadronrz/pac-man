import sys

try:
    from src.controllers.main_controller import MainController
    from src.models.parser.highscores_validator import HighscoresValidator
    from src.models.parser.settings_parser import (
        file_parser,
        SettingsParser,
    )
    from src.models.game_stats import GameStats
except ImportError as e:
    print(e, file=sys.stderr)
    sys.exit(1)

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


def get_exec_dir() -> str:
    """Return directory where the executable is located."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.abspath(os.path.dirname(__file__))


def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource for PyInstaller bundled files."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


def main() -> None:
    """Main entry point for the Pac-Man game."""
    exec_dir = get_exec_dir()

    if len(sys.argv) < 2:
        config_path = os.path.join(exec_dir, "config.json")
        if not os.path.exists(config_path):
            config_path = get_resource_path(
                "default_files/default_config.json"
            )
    else:
        config_path = sys.argv[1]

    settings: SettingsParser = file_parser(config_path)

    hs_file = settings.highscore_filename
    if not os.path.isabs(hs_file):
        hs_path = os.path.join(exec_dir, hs_file)
    else:
        hs_path = hs_file

    highscores = HighscoresValidator(filename=hs_path)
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
