from src.models.directions import Direction
from src.models.ghosts.base import Ghost
from src.models.states import AssetType
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
from pygame import Vector2  # noqa: E402


class Pynky(Ghost):
    """Pink, it attempts to ambush Pac-Man by aiming for
    the space four tiles ahead of his current direction."""

    def __init__(self, position: Vector2) -> None:
        super().__init__(position)
        self.current_asset = AssetType.PINKY_RIGHT
        self.assets = (AssetType.PINKY_LEFT, AssetType.PINKY_RIGHT)

    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculates the target grid cell to reach."""
        target_x = pacman_cell[0] + (pacman_dir.x * 4)
        target_y = pacman_cell[1] + (pacman_dir.y * 4)
        return (target_x, target_y)
