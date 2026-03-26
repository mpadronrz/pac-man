from enum import Enum
from typing import Optional
from src.controllers.screen_controller import ScreenController, ScreenType
from src.models.parser.highscores_validator import HighscoresValidator
from src.views.title_renderer import TitleRenderer
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


class TitleViewState(Enum):
    """Enumeration of the different views within the title screen."""

    MAIN = 1
    HIGHSCORES = 2
    INSTRUCTIONS = 3


class TitleController(ScreenController):
    """Handles the logic and input for the title screen and menus."""

    def __init__(
        self,
        renderer: TitleRenderer,
        highscores_validator: HighscoresValidator,
        screen: pygame.Surface,
        game_surface: pygame.Surface,
        game_rect: pygame.Rect,
    ) -> None:
        """Initialize the title screen with its dependencies."""
        self.renderer = renderer
        self.highscores_validator = highscores_validator
        self.screen = screen
        self.game_surface = game_surface
        self.game_rect = game_rect

        self.options: list[str] = [
            "Start Game",
            "Highscores",
            "Instructions",
            "Exit",
        ]
        self.selected_index: int = 0
        self.current_view: TitleViewState = TitleViewState.MAIN

    def run(
        self, dt: float, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """Execute a single frame for the title screen."""
        next_screen = self._handle_input(events)
        if next_screen is not None:
            return next_screen

        self.screen.fill((0, 0, 0))

        if self.current_view == TitleViewState.MAIN:
            self.renderer.render_title(self)
        elif self.current_view == TitleViewState.HIGHSCORES:
            self.renderer.render_highscores(
                self, self.highscores_validator.scores
            )
        elif self.current_view == TitleViewState.INSTRUCTIONS:
            self.renderer.render_instructions(self)

        self.screen.blit(self.game_surface, self.game_rect)

        return None

    def _handle_input(
        self, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """Process keyboard input based on the current active view."""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.current_view == TitleViewState.MAIN:
                    next_screen = self._handle_main_menu_input(event.key)
                    if next_screen is not None:
                        return next_screen
                else:
                    self._handle_sub_menu_input(event.key)
        return None

    def _handle_main_menu_input(self, key: int) -> Optional[ScreenType]:
        """Handle input when in the main menu view."""
        if key == pygame.K_UP:
            if self.selected_index > 0:
                self.selected_index -= 1
        elif key == pygame.K_DOWN:
            if self.selected_index < len(self.options) - 1:
                self.selected_index += 1
        elif key == pygame.K_RETURN:
            return self._process_selection()
        return None

    def _handle_sub_menu_input(self, key: int) -> None:
        """Handle input when in highscores or instructions view."""
        if key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.current_view = TitleViewState.MAIN

    def _process_selection(self) -> Optional[ScreenType]:
        """Determine the next state based on the menu selection."""
        if self.selected_index == 0:
            return ScreenType.GAME
        elif self.selected_index == 1:
            self.current_view = TitleViewState.HIGHSCORES
        elif self.selected_index == 2:
            self.current_view = TitleViewState.INSTRUCTIONS
        elif self.selected_index == 3:
            pygame.event.post(pygame.event.Event(pygame.QUIT))
        return None
