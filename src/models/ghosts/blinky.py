from src.models.directions import Direction
from src.models.ghosts.base import Ghost
from src.models.states import AssetType
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
from pygame import Vector2  # noqa: E402


class Blinky(Ghost):
    """Red, it relentlessly chases Pac-Man by directly
    targeting his exact current tile on the maze."""
    def __init__(self, position: Vector2) -> None:
        super().__init__(position)
        self.current_asset = AssetType.BLINKY_RIGHT
        self.assets = (AssetType.BLINKY_LEFT, AssetType.BLINKY_RIGHT)

    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculates the target grid cell to reach."""
        target_x = pacman_cell[0]
        target_y = pacman_cell[1]
        return (target_x, target_y)
