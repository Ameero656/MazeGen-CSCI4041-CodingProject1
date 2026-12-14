"""

Project 2 - Stage 2

"""

from dataclasses import dataclass
from maze_decorator import MazeDecorator

MOVES: dict[str, tuple[int, int, str]] = {
    "N": (-1, 0, "north"),
    "S": (1, 0, "south"),
    "E": (0, 1, "east"),
    "W": (0, -1, "west"),
}

@dataclass
class Run:
    valid: bool
    reason: str
    moves: int
    remaining_battery: int
    path: list[tuple[int, int]]

    


class MazeWalker:
    def __init__(self, filepath: str):
        self.decorator = MazeDecorator.from_json(filepath)
        self.grid = self.decorator.grid
        self.rows = self.decorator.rows
        self.cols = self.decorator.cols
        self.start, self.end = self.find_endpoints()

    def find_endpoints(self) -> tuple[tuple[int, int], tuple[int, int]]:
        """finds start and finish for verify; pre-verification"""
        start = end = None
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c].cell.player:
                    start = (r, c)
                if self.grid[r][c].cell.is_end:
                    end = (r, c)
        if start is None or end is None:
            raise ValueError("Maze must contain both a start (player) and an end cell.")
        return start, end

    def verify(self, route: list[str], max_battery: int) -> Run:
        """verifies a route given a player's max battery"""
        r, c = self.start
        battery = max_battery
        path = [(r, c)]

        for step, direction in enumerate(route, start=1):
            if direction not in MOVES:
                return Run(False, f"Step {step}: invalid direction '{direction}'", step - 1, battery, path)

            dr, dc, wall_attr = MOVES[direction]

            # check wall on current cell
            if getattr(self.grid[r][c].cell, wall_attr):
                return Run(False, f"Step {step}: hit {wall_attr} wall at {(r, c)}", step - 1, battery, path)

            nr, nc = r + dr, c + dc
            if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                return Run(False, f"Step {step}: out of bounds at {(nr, nc)}", step - 1, battery, path)

            # move and drain battery based on destination cell cost
            r, c = nr, nc
            target = self.grid[r][c]
            battery -= target.cost
            path.append((r, c))

            if battery < 0:
                return Run(False, f"Step {step}: battery depleted at {(r, c)}", step, battery, path)

            # recharge if standing on a charging station
            if target.is_charger:
                battery = max_battery

        if (r, c) != self.end:
            return Run(False, f"Route ended at {(r, c)}, not exit {self.end}", len(route), battery, path)

        return Run(True, "Reached exit!", len(route), battery, path)

    def paint_path(self, path: list[tuple[int, int]]) -> str:
        """writes over the decorated_maze string with a given route/path"""
        base_str = self.decorator.engine.get_maze_str()
        decorated_str = self.decorator.paint_flood(base_str)
        canvas = [list(line) for line in decorated_str.splitlines()]

        for r, c in path:
            line_idx = 2 * r + 1
            char_idx = 4 * c + 2
            # mark visited path cells with '.' without overwriting '*', '$', or 'C'
            if canvas[line_idx][char_idx] not in ("*", "$", "C"):
                canvas[line_idx][char_idx] = "."

        return "\n".join("".join(row) for row in canvas)


if __name__ == "__main__":
    walker = MazeWalker("decorated_maze")
    result = walker.verify(["E", "S", "E"], max_battery=20)
    print(result)
    print(walker.paint_path(result.path))
        