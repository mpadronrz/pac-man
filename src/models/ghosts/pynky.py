from src.models.directions import Direction
from src.models.ghosts.base import Ghost
from src.models.states import AssetType


class Pynky(Ghost):
    """Model for the Pynky ghost."""
    def __init__(self, position, speed = 100):
        super().__init__(position, speed)
        self.current_asset = AssetType.PINKY_RIGHT
        self.assets = (AssetType.PINKY_LEFT, AssetType.PINKY_RIGHT)

    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculates the target grid cell to reach."""
        target_x = pacman_cell[0] + (pacman_dir.x * 2)
        target_y = pacman_cell[1] + (pacman_dir.y * 2)
        return (target_x, target_y)
