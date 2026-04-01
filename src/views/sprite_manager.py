import os
import sys
from typing import Dict

from src.constants import SPRITE_SCALE_RATIO
from src.models.states import AssetType

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource for PyInstaller bundled files."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class SpriteManager:
    """Manages the loading, scaling, and retrieval of game assets."""

    def __init__(self) -> None:
        """Initializes the sprite manager with an empty cache."""
        self.assets: Dict[AssetType, pygame.Surface] = {}

    def scale(self, surface: pygame.Surface, factor: float) -> pygame.Surface:
        """Scales a given surface by a specific multiplier."""
        width = int(surface.get_width() * factor)
        height = int(surface.get_height() * factor)
        return pygame.transform.scale(surface, (width, height))

    def _load_and_scale(self, path: str) -> pygame.Surface:
        """Helper to load an image from disk and scale it immediately."""
        absolute_path = get_resource_path(path)
        surface = pygame.image.load(absolute_path).convert_alpha()
        return self.scale(surface, float(SPRITE_SCALE_RATIO))

    def load_assets(self, assets_dir: str) -> None:
        """Loads and scales individual asset files into the cache."""
        self.assets[AssetType.PACMAN_OPENED] = self._load_and_scale(
            os.path.join(assets_dir, "pacman_opened.png")
        )
        self.assets[AssetType.PACMAN_CLOSED] = self._load_and_scale(
            os.path.join(assets_dir, "pacman_closed.png")
        )
        self.assets[AssetType.BLINKY_LEFT] = self._load_and_scale(
            os.path.join(assets_dir, "blinky_left.png")
        )
        self.assets[AssetType.BLINKY_RIGHT] = self._load_and_scale(
            os.path.join(assets_dir, "blinky_right.png")
        )
        self.assets[AssetType.PINKY_LEFT] = self._load_and_scale(
            os.path.join(assets_dir, "pinky_left.png")
        )
        self.assets[AssetType.PINKY_RIGHT] = self._load_and_scale(
            os.path.join(assets_dir, "pinky_right.png")
        )
        self.assets[AssetType.INKY_LEFT] = self._load_and_scale(
            os.path.join(assets_dir, "inky_left.png")
        )
        self.assets[AssetType.INKY_RIGHT] = self._load_and_scale(
            os.path.join(assets_dir, "inky_right.png")
        )
        self.assets[AssetType.CLYDE_LEFT] = self._load_and_scale(
            os.path.join(assets_dir, "clyde_left.png")
        )
        self.assets[AssetType.CLYDE_RIGHT] = self._load_and_scale(
            os.path.join(assets_dir, "clyde_right.png")
        )
        self.assets[AssetType.FRIGHTENED_GHOST] = self._load_and_scale(
            os.path.join(assets_dir, "frightened_ghost.png")
        )

    def get_asset(
        self, asset_type: AssetType, rotation: int = 0
    ) -> pygame.Surface:
        """Retrieves and optionally rotates an asset from the cache."""
        sprite = self.assets[asset_type]
        if rotation != 0:
            return pygame.transform.rotate(sprite, rotation)
        return sprite
