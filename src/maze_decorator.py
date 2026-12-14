"""

Project 2 - Stage 1

"""

from maze_engine import MazeEngine
from models import DecoratedCell, Cell
from dataclasses import asdict

import random, math
import json

class MazeDecorator:
    def __init__(self, filepath: str):
        self.engine = MazeEngine.from_json(filepath)
        self.rows = self.engine.rows
        self.cols = self.engine.cols
        self.grid: list[list[DecoratedCell]] = [
            [DecoratedCell(cell=c, cost=1) for c in row]
            for row in self.engine.maze
        ]

    def flood_maze(
        self,
        pools: int,
        radi_range: tuple[float, float] = (1.0, 3.0),
        max_extra_cost: int = 3,
        seed: int | None = None,
    ) -> None:
        
        rng = random.Random(seed)

        for _ in range(pools):
            cr = rng.randint(0, self.rows - 1)
            cc = rng.randint(0, self.cols - 1)
            radius = rng.uniform(*radi_range)
            bound = math.ceil(radius)

            for r in range(max(0, cr - bound), min(self.rows, cr + bound + 1)):
                for c in range(max(0, cc - bound), min(self.cols, cc + bound + 1)):
                    dist = math.hypot(r - cr, c - cc)
                    if dist <= radius:
                        # linear falloff
                        intensity = 1.0 - (dist / radius) if radius > 0 else 1.0
                        extra_cost = max(1, round(intensity * max_extra_cost))
                        self.grid[r][c].cost += extra_cost


    def paint_flood(self, maze_str: str):
        """"""
        canvas = [list(line) for line in maze_str.splitlines()]

        for r in range(self.rows):
            for c in range(self.cols):
                cost = self.grid[r][c].cost
                if cost <= 1:
                    continue

                line_idx = 2 * r + 1
                char_idx = 4 * c + 2

                if canvas[line_idx][char_idx] == " ": # preserves existing tokens
                    if cost <= 9: canvas[line_idx][char_idx] = str(cost) # draws the cost number (capped at 9)
                    else: canvas[line_idx][char_idx] = "~" # 10 (max flood/cost)

        return "\n".join("".join(row) for row in canvas)


    def to_json(self, filepath: str) -> None:
        """"""
        data = {
            "rows": self.rows,
            "cols": self.cols,
            "grid": [[asdict(cell) for cell in row] for row in self.grid],
        }
        
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    


if __name__ == "__main__":
    decorator = MazeDecorator("maze")
    decorator.flood_maze(4, (1.0, 3.0), max_extra_cost=10)
    base_str = decorator.engine.get_maze_str()
    print(decorator.paint_flood(base_str))
    decorator.to_json("decorated_maze")