import os
from typing import Optional
from collections import deque
import random
from src.controllers.screen_controller import ScreenController, ScreenType
from src.views.game_renderer import GameRenderer
from src.models import PacMan, Maze, Direction, GameStats, PelletEffect
from src.models.ghosts import Ghost, Blinky, Inky, Pynky, Clyde
from src.models.parser.settings_parser import SettingsParser
from src.constants import CELL_SIZE, CELL_CENTER, COLLISION_THRESHOLD
from mazegenerator.mazegenerator import MazeGenerator

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


class GameController(ScreenController):

    def __init__(
        self,
        renderer: GameRenderer,
        settings: SettingsParser,
        game_stats: GameStats,
    ) -> None:
        self.renderer = renderer
        self.settings = settings
        self.game_stats = game_stats
        self.pacman = PacMan(pygame.Vector2(), Direction.RIGHT)
        self.ghosts: tuple[Ghost, ...] = (
            Blinky(pygame.Vector2(CELL_CENTER, CELL_CENTER)),
            Inky(
                pygame.Vector2(
                    (self.settings.width - 1) * CELL_SIZE + CELL_CENTER,
                    CELL_CENTER,
                )
            ),
            Pynky(
                pygame.Vector2(
                    CELL_CENTER,
                    (self.settings.height - 1) * CELL_SIZE + CELL_CENTER,
                )
            ),
            Clyde(
                pygame.Vector2(
                    (self.settings.width - 1) * CELL_SIZE + CELL_CENTER,
                    (self.settings.height - 1) * CELL_SIZE + CELL_CENTER,
                )
            ),
        )
        self._prepare_level(seed = self.settings.seed)
        self.pause = False
        self.options: list[str] = ["Resume Game", "Quit Game"]
        self.selected_index: int = 0
        self.cheat_mode = False
        self.key_queue: deque[int] = deque(maxlen=4)

    def _prepare_level(self, seed: int = 0) -> None:
        self.timer = 0.0
        self.pause = False
        self.power_up_timer: Optional[float] = None
        level_matrix = MazeGenerator(
            (self.settings.width, self.settings.height), seed = seed
        ).maze
        self.maze = Maze(level_matrix)
        self._respawn_entities()
        self.renderer.new_level_setup(self.maze)

    def _find_safe_spawn(self) -> pygame.Vector2:
        center_row = self.settings.height // 2
        center_col = self.settings.width // 2
        for radius in range(max(self.settings.height, self.settings.width)):
            for r in range(center_row - radius, center_row + radius + 1):
                for c in range(center_col - radius, center_col + radius + 1):
                    if (
                        0 <= r < self.settings.height
                        and 0 <= c < self.settings.width
                    ):
                        if self.maze.matrix[r][c] != 15:
                            x = c * CELL_SIZE + CELL_CENTER
                            y = r * CELL_SIZE + CELL_CENTER
                            return pygame.Vector2(x, y)
        return pygame.Vector2(0, 0)

    def _respawn_entities(self) -> None:
        pacman_pos = self._find_safe_spawn()
        self.pacman.spawn_at(pacman_pos)
        for ghost in self.ghosts:
            ghost.respawn()

    def _handle_input(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                self.key_queue.append(event.key)
                if self.key_queue == deque(
                    [pygame.K_o, pygame.K_k, pygame.K_t, pygame.K_o]
                ):
                    self.cheat_mode = True
                if event.key == pygame.K_ESCAPE:
                    self.pause = True
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.pacman.change_direction(Direction.RIGHT)
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.pacman.change_direction(Direction.LEFT)
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.pacman.change_direction(Direction.UP)
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.pacman.change_direction(Direction.DOWN)
                if self.cheat_mode is True:
                    self._handle_cheatmode_key(event.key)

    def _handle_cheatmode_key(self, key: int) -> None:
        if key == pygame.K_p:
            self.game_stats.add_score("pellet")
        elif key == pygame.K_t:
            row = random.randint(0, self.settings.height - 1)
            col = random.randint(0, self.settings.width - 1)
            self.pacman.spawn_at(
                pygame.Vector2(
                    CELL_SIZE * col + CELL_CENTER,
                    CELL_SIZE * row + CELL_CENTER,
                )
            )
        elif key == pygame.K_l:
            self.game_stats.lives += 1
        elif key == pygame.K_o:
            self.timer -= 10

    def run(
        self, dt: float, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        if self.pause:
            return self._run_pause_screen(events)

        self._handle_input(events)

        self.timer += dt
        if self.timer > self.settings.level_max_time:
            self._prepare_level(seed=self.settings.seed)
            return ScreenType.END
        if self.power_up_timer is not None:
            self.power_up_timer -= dt
            if self.power_up_timer <= 0:
                self.power_up_timer = None
                self._change_state(False)

        self._move_entities(dt)
        pellet_final_state = self._handle_pellet_eaten()
        collision_final_state = self._handle_collision()
        self.renderer.render_game(
            self.pacman,
            self.ghosts,
            self.maze,
            self.game_stats,
            dt,
            self.cheat_mode,
            self.settings.level_max_time - self.timer
        )
        if pellet_final_state is not None or collision_final_state is not None:
            return ScreenType.END
        return None

    def _move_entities(self, dt: float) -> None:
        """
        moves all characters
        """
        dt = min(dt, 0.1)
        self.pacman.move(self.maze, dt)
        for ghost in self.ghosts:
            ghost.move(
                self.maze, dt, self.pacman.current_cell, self.pacman.direction
            )

    def _handle_collision(self) -> Optional[ScreenType]:
        for ghost in self.ghosts:
            distance = self.pacman.position.distance_to(ghost.position)
            if distance < COLLISION_THRESHOLD:
                if ghost.vulnerable:
                    self._eat_ghost(ghost)
                else:
                    return self._handle_pacman_death()
        return None

    def _handle_pacman_death(self) -> Optional[ScreenType]:
        if not self.game_stats.lose_life():
            self._prepare_level(seed=self.settings.seed)
            return ScreenType.END
        self._respawn_entities()
        return None

    def _eat_ghost(self, ghost: Ghost) -> None:
        self.game_stats.add_score("ghost")
        ghost.respawn()

    def _handle_pellet_eaten(self) -> Optional[ScreenType]:
        """
        add points to player and remove pellet from the map
        """
        pellet_effect = self.maze.eat_pellet(self.pacman.current_cell)
        if pellet_effect == PelletEffect.NORMAL:
            self.game_stats.add_score("pellet")
        elif pellet_effect == PelletEffect.SUPER:
            self.power_up_timer = 10.0
            self._change_state(True)
            self.game_stats.add_score("superpellet")
        elif pellet_effect == PelletEffect.GAME_OVER:
            self.game_stats.next_level()
            if self.game_stats.current_level > self.game_stats.max_level:
                self._prepare_level(seed=self.settings.seed)
                return ScreenType.END
            self._prepare_level()
        return None

    def _change_state(self, new_state: bool) -> None:
        """
        changes de state of all characters
        """
        self.pacman.change_status(new_state)
        for ghost in self.ghosts:
            ghost.change_status(new_state)

    def _run_pause_screen(
        self, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """
        Renders the pause menu and and captures key events to move between
        resuming game and exiting game.
        """
        self.renderer.render_pause(self.options, self.selected_index)
        if self._handle_input_pause(events):
            if self.selected_index == 0:
                self.pause = False
                return None
            else:
                self._prepare_level(seed=self.settings.seed)
                return ScreenType.TITLE
        return None

    def _handle_input_pause(self, events: list[pygame.event.Event]) -> bool:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.selected_index = 0
                    return True
                if event.key == pygame.K_RETURN:
                    return True
                elif (
                    event.key == pygame.K_UP or event.key == pygame.K_w
                ) and self.selected_index == 1:
                    self.selected_index = 0
                elif (
                    event.key == pygame.K_DOWN or event.key == pygame.K_s
                ) and self.selected_index == 0:
                    self.selected_index = 1
        return False
