import pygame

from src.controllers.end_controller import EndViewState


class EndRenderer:
    """Handles the visual representation of the end screen."""

    def __init__(self, screen: pygame.Surface) -> None:
        """Initializes the renderer with the main display surface."""
        self.screen = screen
        pygame.font.init()
        self.title_font = pygame.font.Font(None, 74)
        self.text_font = pygame.font.Font(None, 36)

    def render(
        self, view_state: EndViewState, score: int, player_name: str
    ) -> None:
        """Draws the current state of the end screen."""
        self.screen.fill((0, 0, 0))

        if view_state == EndViewState.WIN:
            self._draw_message("YOU WIN!", (0, 255, 0), score)
        elif view_state == EndViewState.LOSE:
            self._draw_message("GAME OVER", (255, 0, 0), score)
        elif view_state == EndViewState.ENTER_NAME:
            self._draw_name_input(score, player_name)

        pygame.display.flip()

    def _draw_message(
        self, text: str, color: tuple[int, int, int], score: int
    ) -> None:
        """Draws the win or lose message and the final score."""
        x_center = self.screen.get_width() // 2

        title_surf = self.title_font.render(text, True, color)
        title_rect = title_surf.get_rect(center=(x_center, 200))
        self.screen.blit(title_surf, title_rect)

        score_surf = self.text_font.render(
            f"SCORE: {score}", True, (255, 255, 255)
        )
        score_rect = score_surf.get_rect(center=(x_center, 300))
        self.screen.blit(score_surf, score_rect)

        prompt_surf = self.text_font.render(
            "PRESS ENTER", True, (150, 150, 150)
        )
        prompt_rect = prompt_surf.get_rect(center=(x_center, 400))
        self.screen.blit(prompt_surf, prompt_rect)

    def _draw_name_input(self, score: int, player_name: str) -> None:
        """Draws the highscore name entry interface."""
        x_center = self.screen.get_width() // 2

        title_surf = self.title_font.render(
            "NEW HIGHSCORE!", True, (255, 215, 0)
        )
        title_rect = title_surf.get_rect(center=(x_center, 150))
        self.screen.blit(title_surf, title_rect)

        score_surf = self.text_font.render(
            f"SCORE: {score}", True, (255, 255, 255)
        )
        score_rect = score_surf.get_rect(center=(x_center, 250))
        self.screen.blit(score_surf, score_rect)

        name_surf = self.title_font.render(
            f"NAME: {player_name}_", True, (255, 255, 255)
        )
        name_rect = name_surf.get_rect(center=(x_center, 350))
        self.screen.blit(name_surf, name_rect)
