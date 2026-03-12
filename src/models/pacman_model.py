class PacMan:
    """
    Model for pacman player
    Atributes
        position: tuple[int, int]: Pacmans pixel at given time
        powerd_up: bool Indicates if it can eat ghosts
        direction: tuple[int, int]: direction in whihc to move
        new_direction: Optional[tuple[int, int]]: next direction in whihc to move
    """
    def __init__(self):
        pass

    def move(self, dt: float) -> None:
        """
        change pacman's pixels
        """
        pass

    def change_status(powerd_up: bool) -> None:
        """
        change pacmans powerd up to true / false
        """
        pass

    def change_direction(new_direction: tuple[int, int]) -> None:
        """
        sets new direction
        input:
            new_direction:tuple[int, int]: new direction in which pacman moves
        """
        pass

