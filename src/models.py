from dataclasses import dataclass


@dataclass
class Cell:
    """"""
    north: bool = True
    south: bool = True
    east: bool = True
    west: bool = True
    player: bool = False
    is_room: bool = False
    is_end: bool = False

@dataclass 
class Room: # always rectangular rooms
    """"""
    def __init__(self, room: list[list[Cell]]):
        self.room = room
        self.rows, self.cols = (len(room), len(room[0]))

    room: list[list[Cell]]
    rows: int
    cols: int

@dataclass
class DecoratedCell:
    """"""
    cell: Cell
    cost: int = 1
    is_charger: bool = False