
from models import Cell, Room

room_1x2 = Room(
    [[Cell(is_room=True, east=False, north=False), Cell(is_room=True, west=False, south=False)]] 
)

room_2x1 = Room(
    [[Cell(is_room=True, south=False, west=False)],
     [Cell(is_room=True, north=False, east=False)]] 
)

room_2x2 = Room(
    [[Cell(is_room=True, south=False, east=False, west=False), Cell(is_room=True, south=False, west=False)],
     [Cell(is_room=True, north=False, east=False), Cell(is_room=True, north=False, west=False, east=False)]] 
)