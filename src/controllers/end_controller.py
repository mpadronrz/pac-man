import sys
from typing import Optional
from src.controllers.screen_controller import ScreenController, ScreenType
from src.models.parser.highscores_validator import HighscoresValidator
from src.models.states import EndViewState
from src.views.end_renderer import EndRenderer
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


class EndController(ScreenController):
    """Controls the logic and state of the end game screen."""

    def __init__(
        self,
        score: int,
        is_win: bool,
        validator: HighscoresValidator,
        screen: pygame.Surface,
    ) -> None:
        """Initializes the end screen controller."""
        self.player_name = ""
        self.score = score
        self.validator = validator
        self.current_view = EndViewState.WIN if is_win else EndViewState.LOSE
        self.renderer = EndRenderer(screen)
        self.clock = pygame.time.Clock()

    def run(
        self, dt: float, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """Executes the main loop for the end screen."""
        while True:
            next_screen = self._handle_input()
            if next_screen is not None:
                return next_screen

            self.renderer.render(
                self.current_view, self.score, self.player_name
            )
            self.clock.tick(60)

    def _handle_input(self) -> Optional[ScreenType]:
        """Processes keyboard input based on the current view."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit(0)

            if event.type == pygame.KEYDOWN:
                if self.current_view == EndViewState.ENTER_NAME:
                    next_screen = self._handle_name_screen_input(event)
                    if next_screen is not None:
                        return next_screen
                else:
                    if event.key in (pygame.K_BACKSPACE, pygame.K_RETURN):
                        if self.score >= self.validator.scores[-1][1]:
                            self.current_view = EndViewState.ENTER_NAME
                        else:
                            return ScreenType.TITLE

        return None

    def _handle_name_screen_input(
        self, event: pygame.event.Event
    ) -> Optional[ScreenType]:
        """Processes keyboard input for the highscore name entry."""
        if event.key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
        elif event.key == pygame.K_RETURN:
            if len(self.player_name) == 3:
                new_score = (self.player_name, self.score)
                self.validator.add_highscore(new_score)
                return ScreenType.TITLE
        elif event.unicode.isalpha() and len(self.player_name) < 3:
            self.player_name += event.unicode.upper()

        return None
