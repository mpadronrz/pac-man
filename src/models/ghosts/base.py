from abc import ABC, abstractmethod


class Ghost(ABC):
    """
    Model for pacman player
    Atributes
        position: tuple[int, int]: Pacmans pixel at given time
        vulnerable: bool Indicates if it can be eaten by pacman
        direction: tuple[int, int]: direction in whihc to move
        corner: tuple[int, int]
    """
    def __init__(self):
        pass

    @abstractmethod
    def move(self, dt: float) -> None:
        """
        change pacman's pixels
        """
        pass

    def change_status(vulnerable: bool) -> None:
        """
        change pacmans powerd up to true / false
        """
        pass

    def get_eaten() -> None:
        """
        Moves ghost to start position
        """
        pass
