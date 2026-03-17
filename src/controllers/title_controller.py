import sys
from enum import Enum
from typing import Optional, TYPE_CHECKING

import pygame

from src.controllers.screen_controller import ScreenController, ScreenType

if TYPE_CHECKING:
    from src.views.title_renderer import TitleRenderer


class TitleViewState(Enum):
    """Enumeration of the different views within the title screen."""

    MAIN = 1
    HIGHSCORES = 2
    INSTRUCTIONS = 3


class TitleController(ScreenController):
    """Handles the logic and input for the title screen and its sub-menus."""

    def __init__(self, renderer: "TitleRenderer") -> None:
        """
        Initialize the title screen with its dedicated renderer.

        Args:
            renderer: The view component responsible for drawing the menu.
        """
        self.renderer = renderer
        self.options: list[str] = [
            "Start Game",
            "Highscores",
            "Instructions",
            "Exit",
        ]
        self.selected_index: int = 0
        self.current_view: TitleViewState = TitleViewState.MAIN

    def handle_input(self) -> Optional[ScreenType]:
        """
        Process keyboard input based on the current active view.

        Returns:
            The next screen type to transition to, or None to stay.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit(0)

            if event.type == pygame.KEYDOWN:
                if self.current_view == TitleViewState.MAIN:
                    next_screen = self._handle_main_menu_input(event.key)
                    if next_screen:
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
            sys.exit(0)
        return None

    def run(self) -> Optional[ScreenType]:
        """
        Execute the title screen loop iteration.

        Returns:
            The next screen to display.
        """
        next_screen = self.handle_input()

        if self.current_view == TitleViewState.MAIN:
            self.renderer.render_title(self)
        elif self.current_view == TitleViewState.HIGHSCORES:
            self.renderer.render_highscores(self)
        elif self.current_view == TitleViewState.INSTRUCTIONS:
            self.renderer.render_instructions(self)

        return next_screen
