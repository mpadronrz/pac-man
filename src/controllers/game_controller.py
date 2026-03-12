from typing import Optional
from src.controllers.screen_controller import ScreenController, ScreenType


class GameController(ScreenController):
    def __init__(self):
        pass

    def run(self) -> Optional[ScreenType]:
        pass

    def _move_entities(self) -> None:
        pass

    def _check_collision(self) -> bool:
        pass

    def _handle_collision(self) -> None:
        pass

    def _check_pellet(self) -> bool:
        pass

    def _handle_pellet_eaten(self) -> None:
        """
        add points to player and remove pellet from the map
        """
        pass

    def _change_state(self, new_state: bool) -> None:
        """
        changes de state of all characters
        """
        pass
