from src.models.directions import Direction
from src.models.ghosts.base import Ghost
from src.models.states import AssetType
import random


class Inky(Ghost):
    """Blue, it navigates throught the map randomly"""
    def __init__(self, position):
        super().__init__(position)
        self.current_asset = AssetType.INKY_RIGHT
        self.assets = (AssetType.INKY_LEFT, AssetType.INKY_RIGHT)

    def get_target_cell(
        self, pacman_cell: tuple[int, int], pacman_dir: Direction
    ) -> tuple[int, int]:
        """Calculates the target grid cell to reach."""
        offset_x = random.randint(0, 15)
        offset_y = random.randint(0, 15)
        target_x = self.position[0] + offset_x
        target_y = self.position[1] + offset_y
        return (target_x, target_y)
