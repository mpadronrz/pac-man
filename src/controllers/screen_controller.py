from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame  # noqa: E402


class ScreenType(Enum):
    """Enumeration of the different main game screens."""

    TITLE = 1
    GAME = 2
    END = 3


class ScreenController(ABC):
    """Abstract base class for all screen controllers."""

    @abstractmethod
    def run(
        self, dt: float, events: list[pygame.event.Event]
    ) -> Optional[ScreenType]:
        """
        Executes a single frame for the screen.

        Args:
            dt: Delta time since the last frame.
            events: List of pygame events for the current frame.

        Returns:
            Optional[ScreenType]: The next screen to transition to.
        """
        pass
