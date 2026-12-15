"""

Project 2 - Stage 1

"""

from maze_engine import MazeEngine
from models import DecoratedCell, Cell
from dataclasses import asdict
from rooms import *

import random, math
import json
import argparse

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


    def place_chargers(self, count: int, seed: int | None = None) -> None:
        rng = random.Random(seed)
        candidates = []
        for row in self.grid:
            for dc in row:
                if not dc.cell.player and not dc.cell.is_end and not dc.is_charger:
                    candidates.append(dc)

        for dc in rng.sample(candidates, min(count, len(candidates))):
            dc.is_charger = True

    def paint_flood(self, maze_str: str) -> str:
        """"""
        canvas = [list(line) for line in maze_str.splitlines()]

        for r in range(self.rows):
            for c in range(self.cols):

                dc = self.grid[r][c]
                line_idx = 2 * r + 1
                char_idx = 4 * c + 2

                if canvas[line_idx][char_idx] != " ":
                    continue  # Preserve start and end (* and $)
                if dc.is_charger:
                    canvas[line_idx][char_idx] = "C" # charger symbol
                elif dc.cost > 1:
                    canvas[line_idx][char_idx] = str(dc.cost) if dc.cost <= 9 else "~"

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

    @classmethod
    def from_json(cls, filepath: str) -> "MazeDecorator":
        with open(filepath, "r") as f:
            data = json.load(f)

        decorator = cls.__new__(cls)
        decorator.rows = data["rows"]
        decorator.cols = data["cols"]
        decorator.grid = []
        for row in data["grid"]:
            grid_row = []
            for item in row:
                grid_row.append(
                    DecoratedCell(
                        cell=Cell(**item["cell"]),
                        cost=item["cost"],
                        is_charger=item.get("is_charger", False),
                    )
                )
            decorator.grid.append(grid_row)
            


        engine = MazeEngine.__new__(MazeEngine)
        engine.rows = decorator.rows
        engine.cols = decorator.cols
        engine.rooms = []
        engine.maze = [[dc.cell for dc in row] for row in decorator.grid]
        decorator.engine = engine

        return decorator
    


if __name__ == "__main__":
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=str, default="maze")
    parser.add_argument("--pools", type=int, default=0)
    parser.add_argument("--radi", type=float, nargs=2, default=[1.0, 3.0], metavar=("R", "C"))
    parser.add_argument("--chargers", type=int, default=0)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--out", type=str, default="decorated_maze")

    args = parser.parse_args()

    decorator = MazeDecorator(args.file)
    decorator.flood_maze(
        pools=args.pools, 
        radi_range=args.radi, 
        max_extra_cost=10, 
        seed=args.seed
    )
    
    decorator.place_chargers(count=args.chargers, seed=args.seed)
    base_str = decorator.engine.get_maze_str()
    print(decorator.paint_flood(base_str))
    decorator.to_json(args.out)