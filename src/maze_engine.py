

"""

Project 1 - 

"""



import random
import json
import argparse
from dataclasses import asdict
from models import Cell, DecoratedCell, Room
from rooms import *


OPEN: int = 0
PLAYER: int = 1
END: int = 2

TOKEN_TO_STR: dict[int, str] = {
    OPEN: " ",
    PLAYER: "*",
    END: "$"
}

class MazeEngine:
    def __init__(self, size: tuple[int, int], start: tuple[int, int], end:tuple[int, int], rooms: list[Room]) -> None:
        self.rows, self.cols = size
        self.reset_maze(start, end)
        self.rooms = rooms

    @staticmethod
    def find_endpoints(maze: list[list[DecoratedCell]], size: tuple[int, int]) -> tuple[tuple[int, int], tuple[int, int]]:
        """finds start and finish for verify; pre-verification"""
        start = end = None
        for r in range(size[0]):
            for c in range(size[1]):
                if maze[r][c].cell.player:
                    start = (r, c)
                if maze[r][c].cell.is_end:
                    end = (r, c)
        if start is None or end is None:
            raise ValueError("Maze must contain both a start (player) and an end cell.")
        return start, end

    def reset_maze(self, start: tuple[int, int], end:tuple[int, int]) -> None:
        """"""
        self.maze = [
            [Cell() for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

        self.maze[start[0]][start[1]].player = True
        self.maze[end[0]][end[1]].is_end = True

    def place_rooms(self, rng: random.Random, max_attempts: int = 100) -> list[list[tuple[int, int]]]:
        """Places rooms via trial-and-error. Returns a list of cell-coordinate lists for each placed room."""
        placed_rooms: list[list[tuple[int, int]]] = []

        def is_vacant(r_start: int, c_start: int, rows: int, cols: int) -> bool:
            for r in range(r_start, r_start + rows):
                for c in range(c_start, c_start + cols):
                    if self.maze[r][c].is_room or self.maze[r][c].is_end:
                        return False
            return True

        for room in self.rooms:
            if room.rows > self.rows - 2 or room.cols > self.cols - 2:
                continue  # room is larger than the entire maze; skip

            for _ in range(max_attempts):
                r_start = rng.randint(1, self.rows - room.rows - 1)
                c_start = rng.randint(1, self.cols - room.cols - 1)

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
        """"""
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
                if cell.player:
                    token = TOKEN_TO_STR[PLAYER]
                elif cell.is_end:
                    token = TOKEN_TO_STR[END]
                else:
                    token = TOKEN_TO_STR[OPEN]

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

    def clean_walls(self) -> None:
        """"""
        def is_valid_cell(r: int, c: int):
            return r >= 0 and r < self.rows and c >=0 and c < self.cols

        offsets = [(-1, 0), (1, 0), (0, 1), (0, -1)] # adjacent cells: north, south, east, west
        
        for r in range(self.rows):
            for c in range(self.cols):
                current_cell = self.maze[r][c]
                for direction, (dr, dc) in enumerate(offsets):
                    if not is_valid_cell(r+dr, c+dc): continue
                
                    adjacent_cell = self.maze[r+dr][c+dc]

                    inconsistent = (
                        direction == 0 and current_cell.north != adjacent_cell.south or
                        direction == 1 and current_cell.south != adjacent_cell.north or
                        direction == 2 and current_cell.east != adjacent_cell.west or
                        direction == 3 and current_cell.west != adjacent_cell.east
                    )
                    
                    if (inconsistent): self.remove_wall((r, c), (r+dr, c+dc)) # assume wall breaks override loose walls
                     

    def generate_maze_kruskal(self, num_loops: int = 1, seed: int | None = None) -> None:
        """"""
        rng = random.Random(seed)

        self.place_rooms(rng)
        self.clean_walls()

        parent: dict[tuple[int, int], tuple[int, int]] = {}

        def find(x: tuple[int, int]) -> tuple[int, int]:
            if parent.setdefault(x, x) != x:
                parent[x] = find(parent[x])
            return parent[x]

        def union(a: tuple[int, int], b: tuple[int, int]) -> bool:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
            return True

        
        edges: list[tuple[tuple[int, int], tuple[int, int]]] = []
        # union already-open passages and collect breakable walls
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.maze[r][c]

                # check east neighbor
                if c + 1 < self.cols:
                    east_cell = self.maze[r][c + 1]
                    if not cell.east:
                        union((r, c), (r, c + 1))
                    elif not (cell.is_room or east_cell.is_room):
                        edges.append(((r, c), (r, c + 1)))

                # check south neighbor
                if r + 1 < self.rows:
                    south_cell = self.maze[r + 1][c]
                    if not cell.south:
                        union((r, c), (r + 1, c))
                    elif not (cell.is_room or south_cell.is_room):
                        edges.append(((r, c), (r + 1, c)))

        # shuffle walls and run Kruskal's
        rng.shuffle(edges)
        remaining_edges = []
        for a, b in edges:
            if union(a, b):
                self.remove_wall(a, b)
            else:
                remaining_edges.append((a, b))

        # add loops by removing a percentage of leftover walls
        for a, b in remaining_edges[:num_loops]:
            self.remove_wall(a, b)
    
    def to_json(self, filepath: str) -> None:
        """"""
        data = {
            "rows": self.rows,
            "cols": self.cols,
            "grid": [[asdict(cell) for cell in row] for row in self.maze],
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def from_json(cls, filepath: str) -> "MazeEngine":
        with open(filepath, "r") as f:
            data = json.load(f)

        engine = cls.__new__(cls)  # bypass __init__ so don't need start/rooms
        engine.rows = data["rows"]
        engine.cols = data["cols"]
        engine.rooms = []
        engine.maze = [
            [Cell(**cell_data) for cell_data in row]
            for row in data["grid"]
        ]
        return engine

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, nargs=2, default=[9, 10], metavar=("R", "C"))
    parser.add_argument("--start", type=int, nargs=2, default=[4, 0], metavar=("R", "C"))
    parser.add_argument("--end", type=int, nargs=2, default=[4, 9], metavar=("R", "C"))
    parser.add_argument("--loops", type=int, default=10)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--out", type=str, default="maze")

    args = parser.parse_args()

    engine = MazeEngine(
        size=tuple(args.size),
        start=tuple(args.start),
        end=tuple(args.end),
        rooms=[room_2x1, room_2x2],
    )
    engine.generate_maze_kruskal(num_loops=args.loops, seed=args.seed)
    print(engine.get_maze_str())
    engine.to_json(args.out)
