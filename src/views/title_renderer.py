from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from src.controllers.title_controller import TitleController


class TitleRenderer:
    """Handles drawing the title screen and its sub-menus to the display."""

    def __init__(self, surface: pygame.Surface) -> None:
        """
        Initialize the renderer.

        Args:
            surface: The main display surface.
        """
        self.surface = surface
        self.font = pygame.font.Font(None, 48)
        self.color_normal = (255, 255, 255)
        self.color_selected = (255, 255, 0)

    def render_title(self, controller: "TitleController") -> None:
        """
        Draw the main menu options on the screen.

        Args:
            controller: The state of the title screen.
        """
        self.surface.fill((0, 0, 0))
        start_y = 200

        for index, option_text in enumerate(controller.options):
            color = self.color_normal
            if index == controller.selected_index:
                color = self.color_selected

            text_surface = self.font.render(option_text, True, color)
            rect = text_surface.get_rect(center=(400, start_y + index * 60))
            self.surface.blit(text_surface, rect)

        pygame.display.flip()

    def render_highscores(self, controller: "TitleController") -> None:
        """
        Draw the highscores view.

        Args:
            controller: The state of the title screen.
        """
        self.surface.fill((0, 0, 0))
        text = "Highscores"
        text_surface = self.font.render(text, True, self.color_normal)
        rect = text_surface.get_rect(center=(400, 300))
        self.surface.blit(text_surface, rect)
        pygame.display.flip()

    def render_instructions(self, controller: "TitleController") -> None:
        """
        Draw the instructions view.

        Args:
            controller: The state of the title screen.
        """
        self.surface.fill((0, 0, 0))
        text = "Instructions: Arrow keys to move, Enter to select"
        text_surface = self.font.render(text, True, self.color_normal)
        rect = text_surface.get_rect(center=(400, 300))
        self.surface.blit(text_surface, rect)
        pygame.display.flip()
