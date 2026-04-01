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
    """
    Orchestrates the main game logic, entity updates, and user input.

    Connects the GameRenderer (View) with the models (PacMan, Ghosts, Maze)
    and handles the transition between different game states.
    """
    def __init__(
        self,
        renderer: GameRenderer,
        settings: SettingsParser,
        game_stats: GameStats,
    ) -> None:
        """
        Initializes the GameController.

        Args:
            renderer: The GameRenderer instance for drawing the game state.
            settings: The parsed configuration settings.
            game_stats: The tracker for score, lives, and current level.
        """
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
        """
        Initializes or resets the level, generating a new maze and
        spawning entities

        Args:
            seed: The seed used for random maze generation. Defaults to 0.
        """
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
        """
        Finds a safe starting position for Pac-Man near the maze center.

        Returns:
            A pygame.Vector2 representing the safe coordinates in pixels.
        """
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
        """
        Respawns Pac-Man at a safe location and resets ghosts
        to their initial states.
        """
        pacman_pos = self._find_safe_spawn()
        self.pacman.spawn_at(pacman_pos)
        for ghost in self.ghosts:
            ghost.respawn()

    def _handle_input(self, events: list[pygame.event.Event]) -> None:
        """
        Processes keyboard input for movement, pausing, and cheat mode.

        Args:
            events: A list of Pygame events captured in the current frame.
        """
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
        """
        Processes special inputs when cheat mode is enabled.

        Args:
            key: The Pygame key code pressed by the user.
        """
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
        """
        Main execution loop for the game state.

        Args:
            dt: Delta time since the last frame.
            events: List of current Pygame events.

        Returns:
            A ScreenType enum if a state transition is required
                (e.g., END, TITLE), or None if the game should
                continue running.
        """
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
        Updates the positions of Pac-Man and all ghosts.

        Args:
            dt: Delta time since the last frame.
                Caps at 0.1 to prevent physics clipping.
        """
        dt = min(dt, 0.1)
        self.pacman.move(self.maze, dt)
        for ghost in self.ghosts:
            ghost.move(
                self.maze, dt, self.pacman.current_cell, self.pacman.direction
            )

    def _handle_collision(self) -> Optional[ScreenType]:
        """
        Checks for collisions between Pac-Man and any ghosts.

        Returns:
            ScreenType.END if Pac-Man dies and has no lives left,
            otherwise None.
        """
        for ghost in self.ghosts:
            distance = self.pacman.position.distance_to(ghost.position)
            if distance < COLLISION_THRESHOLD:
                if ghost.vulnerable:
                    self._eat_ghost(ghost)
                else:
                    return self._handle_pacman_death()
        return None

    def _handle_pacman_death(self) -> Optional[ScreenType]:
        """
        Handles the logic when Pac-Man is caught by a non-vulnerable ghost.

        Returns:
            ScreenType.END if the player runs out of lives, otherwise None.
        """
        if not self.game_stats.lose_life():
            self._prepare_level(seed=self.settings.seed)
            return ScreenType.END
        self._respawn_entities()
        return None

    def _eat_ghost(self, ghost: Ghost) -> None:
        """
        Awards points and respawns a ghost that was eaten while vulnerable.

        Args:
            ghost: The Ghost model instance that was eaten.
        """
        self.game_stats.add_score("ghost")
        ghost.respawn()

    def _handle_pellet_eaten(self) -> Optional[ScreenType]:
        """
        Checks if Pac-Man consumed a pellet and applies the
        corresponding effect.

        Returns:
            ScreenType.END if the maximum level is cleared, otherwise None.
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
        Changes the vulnerability state of the characters.

        Args:
            new_state: True if ghosts should become vulnerable,
                False for normal behavior.
        """
        self.pacman.change_status(new_state)
        for ghost in self.ghosts:
            ghost.change_status(new_state)

    def _run_pause_screen(
        self, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """
        Renders the pause menu and captures input to resume or quit.

        Args:
            events: List of current Pygame events.

        Returns:
            ScreenType.TITLE if the player chooses to quit, otherwise None.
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
        """
        Processes keyboard input specifically for the pause menu navigation.

        Args:
            events: List of current Pygame events.

        Returns:
            True if an action was selected (Resume or Quit), False otherwise.
        """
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
