import random
from dataclasses import dataclass

OPEN: int = 0
PLAYER: int = 3

TOKEN_TO_STR: dict[int, str] = {
    OPEN: " ",
    PLAYER: "O",
}


@dataclass
class Cell:
    north: bool = True
    south: bool = True
    east: bool = True
    west: bool = True
    player: bool = False
    is_room: bool = False
    # terrain_cost: int = 1

@dataclass 
class Room: # always rectangular rooms
    def __init__(self, room: list[list[Cell]]):
        self.room = room
        self.rows, self.cols = (len(room), len(room[0]))

    room: list[list[Cell]]
    rows: int
    cols: int



class Maze:
    def __init__(self, size: tuple[int, int], start: tuple[int, int], rooms: list[Room]) -> None:
        self.rows, self.cols = size
        self.reset_maze(start)
        self.rooms = rooms

    def reset_maze(self, start: tuple[int, int]) -> None:
        self.maze = [
            [Cell() for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

        self.maze[start[0]][start[1]].player = True

    def place_rooms(self, rng: random.Random, max_attempts: int = 100) -> list[list[tuple[int, int]]]:
        """Places rooms via trial-and-error. Returns a list of cell-coordinate lists for each placed room."""
        placed_rooms: list[list[tuple[int, int]]] = []

        def is_vacant(r_start: int, c_start: int, rows: int, cols: int) -> bool:
            for r in range(r_start, r_start + rows):
                for c in range(c_start, c_start + cols):
                    if self.maze[r][c].is_room:
                        return False
            return True

        for room in self.rooms:
            if room.rows > self.rows or room.cols > self.cols:
                continue  # room is larger than the entire maze; skip

            for _ in range(max_attempts):
                r_start = rng.randint(0, self.rows - room.rows)
                c_start = rng.randint(0, self.cols - room.cols)

                if is_vacant(r_start, c_start, room.rows, room.cols):
                    room_cells = []
                    for r in range(room.rows):
                        for c in range(room.cols):
                            blueprint = room.room[r][c]
                            target = self.maze[r_start + r][c_start + c]

                            target.north = blueprint.north
                            target.south = blueprint.south
                            target.east = blueprint.east
                            target.west = blueprint.west
                            target.is_room = True

                            room_cells.append((r_start + r, c_start + c))

                    placed_rooms.append(room_cells)
                    break

        return placed_rooms


    def get_maze_str(self) -> str:
        # Top border (check if top-row cells are rooms)
        top_str = "+"
        for c in range(self.cols):
            cell = self.maze[0][c]
            if cell.north:
                top_str += "+++" if cell.is_room else "---"
            else:
                top_str += "   "
            top_str += "+"
        lines = [top_str]

        for r in range(self.rows):
            # Left border (check if left-column cell is a room)
            first_cell = self.maze[r][0]
            if first_cell.west:
                row_str = "+" if first_cell.is_room else "|"
            else:
                row_str = " "
            south_str = "+"

            for c in range(self.cols):
                cell = self.maze[r][c]
                token = TOKEN_TO_STR[PLAYER] if cell.player else TOKEN_TO_STR[OPEN]
                row_str += f" {token} "

                # East wall (shared with (r, c + 1))
                if cell.east:
                    east_is_room = cell.is_room or (c + 1 < self.cols and self.maze[r][c + 1].is_room)
                    row_str += "+" if east_is_room else "|"
                else:
                    row_str += " "

                # South wall (shared with (r + 1, c))
                if cell.south:
                    south_is_room = cell.is_room or (r + 1 < self.rows and self.maze[r + 1][c].is_room)
                    south_str += "+++" if south_is_room else "---"
                else:
                    south_str += "   "
                south_str += "+"

            lines.append(row_str)
            lines.append(south_str)

        return "\n".join(lines)


    def remove_wall(self, a: tuple[int, int], b: tuple[int, int]) -> None:
        """if a and b are not adjacent, nothing happens"""

        r1, c1 = a
        r2, c2 = b
        dr, dc = r2 - r1, c2 - c1 # helper variables to identify direction relationship between a and b

        if dr == 1 and dc == 0:      # b is south of a
            self.maze[r1][c1].south = False
            self.maze[r2][c2].north = False
        elif dr == -1 and dc == 0:   # b is north of a
            self.maze[r1][c1].north = False
            self.maze[r2][c2].south = False
        elif dr == 0 and dc == 1:    # b is east of a
            self.maze[r1][c1].east = False
            self.maze[r2][c2].west = False
        elif dr == 0 and dc == -1:   # b is west of a
            self.maze[r1][c1].west = False
            self.maze[r2][c2].east = False


    def generate_maze_kruskal(self, loop_chance: float = 0.0, seed: int | None = None) -> None:
        rng = random.Random(seed)

if __name__ == "__main__":

    room1 = Room(
        [[Cell(is_room=True), Cell(is_room=True)]] # 1x2 room
    )

    maze = Maze(size=(4, 5), start=(0, 0), rooms=[room1])  
    maze.place_rooms(random.Random())
    print(maze.get_maze_str())