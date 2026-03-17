import sys

import pygame

from src.controllers.title_controller import TitleController
from src.views.title_renderer import TitleRenderer


def main() -> None:
    """Initialize Pygame and test the title screen standalone."""
    pygame.init()

    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    screen_rect = screen.get_rect()

    game_surface = pygame.Surface((800, 600))
    game_rect = game_surface.get_rect(center=screen_rect.center)

    pygame.display.set_caption("Pac-Man Title Test")
    clock = pygame.time.Clock()

    renderer = TitleRenderer(game_surface)
    controller = TitleController(renderer)

    while True:
        next_state = controller.run()

        if next_state is not None:
            print(f"Controller requested state change to: {next_state}")
            break

        screen.fill((0, 0, 0))

        screen.blit(game_surface, game_rect)

        pygame.display.flip()

        clock.tick(60)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
