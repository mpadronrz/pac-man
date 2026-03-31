import sys
from typing import Optional

from src.controllers.end_controller import EndController
from src.controllers.screen_controller import ScreenType
from src.controllers.title_controller import TitleController
from src.controllers.game_controller import GameController

from src.models.game_stats import GameStats
from src.models.parser.highscores_validator import HighscoresValidator
from src.models.parser.settings_parser import SettingsParser

from src.views.sprite_manager import SpriteManager
from src.views.title_renderer import TitleRenderer
from src.views.game_renderer import GameRenderer

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


class MainController:
    """Orchestrates the game state machine and main execution loop."""

    def __init__(
        self,
        settings: SettingsParser,
        highscores: HighscoresValidator,
        game_stats: GameStats,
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
        self.game_stats = game_stats
        self.sprite_manager = SpriteManager()
        self.sprite_manager.load_assets("assets")

        self.title_renderer = TitleRenderer(self.game_surface)
        self.title_controller = TitleController(
            renderer=self.title_renderer,
            highscores_validator=self.highscores,
            screen=self.screen,
            game_surface=self.game_surface,
            game_rect=self.game_rect,
        )
        self.game_renderer = GameRenderer(
            screen=self.screen,
            sprite_manager=self.sprite_manager,
            settings=self.settings,
        )
        self.game_controller = GameController(
            renderer=self.game_renderer,
            settings=self.settings,
            game_stats=game_stats,
        )
        self.end_controller = EndController(
            score=0,
            validator=self.highscores,
            game_stats=game_stats,
            screen=self.screen,
        )

    def run(self) -> None:
        """Executes the master loop, routing to the active state."""
        while self.current_state is not None:
            dt = self.clock.tick(60) / 1000.0
            events: list[pygame.event.Event] = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    sys.exit(0)

            if self.current_state == ScreenType.TITLE:
                next_state = self.title_controller.run(dt, events)
            elif self.current_state == ScreenType.GAME:
                next_state = self.game_controller.run(dt, events)
                if next_state == ScreenType.END:
                    self.end_controller.update_result()
            elif self.current_state == ScreenType.END:
                next_state = self.end_controller.run(dt, events)

            if next_state is not None:
                if (
                    self.current_state != ScreenType.TITLE
                    and next_state == ScreenType.TITLE
                ):
                    self.game_stats.reset_stats()

                self.current_state = next_state

            pygame.display.flip()
