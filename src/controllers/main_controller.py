from typing import Optional

import pygame

from src.controllers.end_controller import EndController
from src.controllers.screen_controller import ScreenType
from src.controllers.title_controller import TitleController
from src.models.parser.highscores_validator import HighscoresValidator
from src.models.parser.settings_parser import SettingsParser
from src.views.title_renderer import TitleRenderer


class MainController:
    """Orchestrates the game state machine and main execution loop."""

    def __init__(
        self,
        settings: SettingsParser,
        highscores: HighscoresValidator,
    ) -> None:
        """Initializes the main controller and pygame display."""
        self.settings = settings
        self.highscores = highscores

        pygame.init()
        pygame.display.set_caption("Pac-Man")

        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()

        self.current_state: Optional[ScreenType] = ScreenType.TITLE
        self.game_surface = pygame.Surface((800, 600))
        self.screen_rect = self.screen.get_rect()
        self.game_rect = self.game_surface.get_rect(
            center=self.screen_rect.center
        )

        self.last_score: int = 0
        self.last_is_win: bool = False

    def run(self) -> None:
        """Executes the master loop, routing to the active state."""
        while self.current_state is not None:
            if self.current_state == ScreenType.TITLE:
                renderer = TitleRenderer(self.game_surface)
                controller = TitleController(
                    renderer=renderer,
                    highscores_validator=self.highscores,
                    screen=self.screen,
                    game_surface=self.game_surface,
                    game_rect=self.game_rect,
                    clock=self.clock,
                )
                self.current_state = controller.run()
            elif self.current_state == ScreenType.GAME:
                """Mocking the game state to test the end screen."""
                # This section right now is hardcoded to bypass the game and
                # move the player to the "win" screen, needs to be replaced
                # once the game part is done
                self.last_score = 5000
                self.last_is_win = True
                self.current_state = ScreenType.END
            elif self.current_state == ScreenType.END:
                end_controller = EndController(
                    score=self.last_score,
                    is_win=self.last_is_win,
                    validator=self.highscores,
                    screen=self.screen,
                )
                self.current_state = end_controller.run()
