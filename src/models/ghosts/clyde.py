from src.constants import CELL_SIZE, CLYDE_RADIUS
from src.models.directions import Direction
from src.models.ghosts.base import Ghost
from src.models.states import AssetType
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
from pygame import Vector2  # noqa: E402


class Clyde(Ghost):
    """Orange, it actively pursues Pac-Man until it gets
    within a CLYDE_RADIUS, at which point it
    retreats towards its designated corner."""
    def __init__(self, position: Vector2) -> None:
        super().__init__(position)
        self.current_asset = AssetType.CLYDE_RIGHT
        self.assets = (AssetType.CLYDE_LEFT, AssetType.CLYDE_RIGHT)

    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculates the target grid cell to reach."""
        dist_sq = self.get_distance(self.current_cell, pacman_cell)
        radius_sq = float(CLYDE_RADIUS**2)

        if dist_sq < radius_sq:
            target_x = int(self.init_position.x // CELL_SIZE)
            target_y = int(self.init_position.y // CELL_SIZE)
            return (target_x, target_y)

        return pacman_cell
