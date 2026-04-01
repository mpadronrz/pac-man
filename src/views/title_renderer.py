from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.controllers.title_controller import TitleController
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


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
        screen_rect = self.surface.get_rect()

        line_spacing = 60
        total_height = len(controller.options) * line_spacing
        start_y = screen_rect.centery - (total_height // 2)

        for index, option_text in enumerate(controller.options):
            color = self.color_normal
            if index == controller.selected_index:
                color = self.color_selected

            text_surface = self.font.render(option_text, True, color)
            rect = text_surface.get_rect(
                center=(screen_rect.centerx, start_y + index * line_spacing)
            )
            self.surface.blit(text_surface, rect)

    def render_highscores(
        self, controller: "TitleController", scores: list[tuple[str, int]]
    ) -> None:
        """
        Draw the highscores view with aligned columns.

        Args:
            controller: The state of the title screen.
            scores: The validated highscores list.
        """
        self.surface.fill((0, 0, 0))
        screen_rect = self.surface.get_rect()

        title_surface = self.font.render("HIGHSCORES", True, self.color_normal)
        title_rect = title_surface.get_rect(centerx=screen_rect.centerx, y=50)
        self.surface.blit(title_surface, title_rect)

        line_spacing = 30
        total_height = len(scores) * line_spacing
        start_y = screen_rect.centery - (total_height // 2)

        rank_x = screen_rect.centerx - 130
        name_x = screen_rect.centerx - 40
        score_x = screen_rect.centerx + 120

        for index, (name, points) in enumerate(scores):
            current_y = start_y + (index * line_spacing)

            rank_text = f"{index + 1}."
            rank_surf = self.font.render(rank_text, True, self.color_normal)
            rank_rect = rank_surf.get_rect(topright=(rank_x, current_y))
            self.surface.blit(rank_surf, rank_rect)

            name_surf = self.font.render(name, True, self.color_normal)
            name_rect = name_surf.get_rect(topleft=(name_x, current_y))
            self.surface.blit(name_surf, name_rect)

            score_text = str(points)
            score_surf = self.font.render(score_text, True, self.color_normal)
            score_rect = score_surf.get_rect(topleft=(score_x, current_y))
            self.surface.blit(score_surf, score_rect)

    def render_instructions(self, controller: "TitleController") -> None:
        """
        Draw the instructions view.

        Args:
            controller: The state of the title screen.
        """
        self.surface.fill((0, 0, 0))
        screen_rect = self.surface.get_rect()

        instructions = [
            "PAC-MAN: GAME INSTRUCTIONS",
            "",
            "OBJECTIVE:",
            "Navigate the maze and consume all pellets.",
            "Avoid ghosts to survive.",
            "",
            "CONTROLS:",
            "Arrow/WASD Keys: Move Pac-Man",
            "Enter: Start/Confirm",
            "ESC: Pause",
            "",
            "RULES:",
            "Eat Super Pellets to make ghosts vulnerable.",
            "Eat vulnerable ghosts for bonus points.",
        ]

        font_height = self.font.get_height()
        total_height = len(instructions) * font_height
        start_y = screen_rect.centery - (total_height // 2)

        for i, line in enumerate(instructions):
            text_surface = self.font.render(line, True, self.color_normal)
            rect = text_surface.get_rect(
                center=(screen_rect.centerx, start_y + (i * font_height))
            )
            self.surface.blit(text_surface, rect)
