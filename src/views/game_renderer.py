from src.models import Maze, PacMan, GameStats, AssetType
from src.models.parser.settings_parser import SettingsParser
from src.models.ghosts import Ghost
from src.constants import CELL_SIZE, CELL_CENTER
from src.views.sprite_manager import SpriteManager
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


PELLET_RADIUS = 3
SUPER_PELLET_RADIUS = 8
WALL_THICKNESS = 2
WALL_COLOR = (33, 33, 255)
PELLET_COLOR = (255, 184, 174)


class GameRenderer:
    """Handles drawing the game screen and the pause screen"""
    def __init__(
        self,
        screen: pygame.Surface,
        sprite_manager: SpriteManager,
        settings: SettingsParser
    ) -> None:
        """
        Initialize the renderer.

        Args:
            screen: The main display surface
            pacman_sprites: pacmans sprites (mouth_open, mouth_close)
            ghost_sprites: sprites for the four ghosts
        """
        self.screen = screen
        self.sprite_manager = sprite_manager

        self.font = pygame.font.Font(None, 48)
        self.pause_font = pygame.font.Font(None, 74)
        self.color_normal = (255, 255, 255)
        self.color_selected = (255, 255, 0)

        self.animation_timer = 0.0
        self.use_open_mouth = True

        game_width = settings.width * CELL_SIZE
        game_height = settings.height * CELL_SIZE
        self.offset_x = (self.screen.get_width() - game_width) // 2
        self.offset_y = (self.screen.get_height() - game_height) // 2
        self.maze_surface = pygame.Surface(
            (game_width + WALL_THICKNESS, game_height + WALL_THICKNESS)
        )

    def new_level_setup(self, maze: Maze) -> None:
        """
        Pre-renders the static maze walls onto a dedicated
        surface for a new level.

        Args:
            maze: The current level's Maze instance.
        """
        self.maze_surface.fill((0, 0, 0))
        self._draw_walls_to_surface(maze)

    def _draw_walls_to_surface(self, maze: Maze) -> None:
        """
        Draws the maze walls onto the maze surface using bitmask logic

        Args:
            maze: The current level's Maze instance containing the wall matrix
        """
        for r, row in enumerate(maze.matrix):
            for c, mask in enumerate(row):
                x = c * CELL_SIZE
                y = r * CELL_SIZE

                if mask == 15:
                    pygame.draw.rect(
                        self.maze_surface,
                        WALL_COLOR,
                        (x, y, CELL_SIZE, CELL_SIZE),
                    )
                else:
                    if mask & 1:
                        pygame.draw.line(
                            self.maze_surface,
                            WALL_COLOR,
                            (x, y),
                            (x + CELL_SIZE, y),
                            WALL_THICKNESS,
                        )
                    if mask & 2:
                        pygame.draw.line(
                            self.maze_surface,
                            WALL_COLOR,
                            (x + CELL_SIZE, y),
                            (x + CELL_SIZE, y + CELL_SIZE),
                            WALL_THICKNESS,
                        )
                    if mask & 4:
                        pygame.draw.line(
                            self.maze_surface,
                            WALL_COLOR,
                            (x, y + CELL_SIZE),
                            (x + CELL_SIZE, y + CELL_SIZE),
                            WALL_THICKNESS,
                        )
                    if mask & 8:
                        pygame.draw.line(
                            self.maze_surface,
                            WALL_COLOR,
                            (x, y),
                            (x, y + CELL_SIZE),
                            WALL_THICKNESS,
                        )

    def render_game(
        self,
        pacman: PacMan,
        ghosts: tuple[Ghost, ...],
        maze: Maze,
        stats: GameStats,
        dt: float,
        cheat_mode: bool,
        time_left: float
    ) -> None:
        """
        Renders the complete current frame of the game.

        Args:
            pacman: The PacMan model instance.
            ghosts: A tuple of Ghost model instances.
            maze: The Maze model instance.
            stats: The GameStats instance for scoring and lives.
            dt: Delta time since the last frame.
            cheat_mode: Boolean indicating if cheat mode is active.
            time_left: The remaining time for the current level.
        """
        self.screen.fill((0, 0, 0))

        self.animation_timer += dt
        if self.animation_timer >= 0.15:
            self.use_open_mouth = not self.use_open_mouth
            self.animation_timer = 0.0

        self.screen.blit(self.maze_surface, (self.offset_x, self.offset_y))
        self._draw_pellets(maze)
        self._draw_pacman(pacman)
        self._draw_ghosts(ghosts)
        self._draw_ui(stats, cheat_mode, time_left)

        pygame.display.flip()

    def _draw_pellets(self, maze: Maze) -> None:
        """
        Draws the normal and super pellets based on the pellet matrix.

        Args:
            maze: The Maze model instance.
        """
        for r, row in enumerate(maze.pellet_maze):
            for c, cell in enumerate(row):
                x = self.offset_x + c * CELL_SIZE + CELL_CENTER
                y = self.offset_y + r * CELL_SIZE + CELL_CENTER
                if cell == 1:
                    pygame.draw.circle(
                        self.screen, PELLET_COLOR, (x, y), PELLET_RADIUS
                    )
                elif cell == 2:
                    pygame.draw.circle(
                        self.screen, PELLET_COLOR, (x, y), SUPER_PELLET_RADIUS
                    )

    def _draw_pacman(self, pacman: PacMan) -> None:
        """
        Draws Pac-Man with the correct rotation and animation frame.

        Args:
            pacman: The PacMan model instance.
        """
        asset_type = (
            AssetType.PACMAN_OPENED
            if self.use_open_mouth
            else AssetType.PACMAN_CLOSED
        )

        angle = pacman.direction.to_angle()
        sprite = self.sprite_manager.get_asset(asset_type, rotation=angle)
        render_pos = (
            pacman.position.x + self.offset_x,
            pacman.position.y + self.offset_y,
        )
        rect = sprite.get_rect(center=render_pos)
        self.screen.blit(sprite, rect)

    def _draw_ghosts(self, ghosts: tuple[Ghost, ...]) -> None:
        """
        Draws the ghosts, handling their normal and frightened states.

        Args:
            ghosts: A tuple of Ghost model instances.
        """
        for ghost in ghosts:
            if ghost.vulnerable:
                asset_type = AssetType.FRIGHTENED_GHOST
            else:
                asset_type = ghost.current_asset
            sprite = self.sprite_manager.get_asset(asset_type)
            render_pos = (
                ghost.position.x + self.offset_x,
                ghost.position.y + self.offset_y,
            )
            rect = sprite.get_rect(center=render_pos)
            self.screen.blit(sprite, rect)

    def _draw_ui(
        self, stats: GameStats, cheat_mode: bool, time_left: float
    ) -> None:
        """
        Draws the user interface including score, timer, lives,
        and cheat mode indicator.

        Args:
            stats: The GameStats instance.
            cheat_mode: Boolean indicating if cheat mode is active.
            time_left: The remaining time for the current level.
        """
        score_surf = self.font.render(
            f"SCORE: {stats.score}", True, (255, 255, 255)
        )
        self.screen.blit(score_surf, (20, 20))

        level_surf = self.font.render(
            f"LEVEL: {stats.current_level}", True, (255, 255, 255)
        )
        level_rect = level_surf.get_rect()
        level_rect.bottomleft = (20, self.screen.get_height() - 20)
        self.screen.blit(level_surf, level_rect)

        timer_surf = self.font.render(
            f"Timer: {time_left:.1f}", True, (255, 255, 255)
        )
        timer_rect = timer_surf.get_rect()
        timer_rect.topright = (self.screen.get_width() - 20, 20)
        self.screen.blit(timer_surf, timer_rect)

        if cheat_mode:
            cheat_surf = self.font.render(
                "CHEAT_MODE", True, (255, 255, 255)
            )
            cheat_rect = cheat_surf.get_rect()
            cheat_rect.midtop = (self.screen.get_width() // 2, 20)
            self.screen.blit(cheat_surf, cheat_rect)

        life_sprite = self.sprite_manager.get_asset(AssetType.PACMAN_OPENED)
        life_sprite = pygame.transform.scale(life_sprite, (24, 24))
        for i in range(stats.lives):
            x = self.offset_x + (i * 30)
            y = self.screen.get_height() - 40
            self.screen.blit(life_sprite, (x, y))

    def render_pause(self, options: list[str], selected_index: int) -> None:
        """
        Renders the pause menu screen.

        Args:
            options: A list of string options to display in the menu.
            selected_index: The index of the currently selected option.
        """
        screen_rect = self.screen.get_rect()

        title_surf = self.pause_font.render("PAUSED", True, (255, 255, 0))
        title_rect = title_surf.get_rect(centerx=screen_rect.centerx, y=200)
        self.screen.blit(title_surf, title_rect)

        for i, text in enumerate(options):
            color = (255, 255, 0) if i == selected_index else (255, 255, 255)
            opt_surf = self.font.render(text, True, color)
            opt_rect = opt_surf.get_rect(
                centerx=screen_rect.centerx, y=350 + i * 60
            )
            self.screen.blit(opt_surf, opt_rect)

        pygame.display.flip()
