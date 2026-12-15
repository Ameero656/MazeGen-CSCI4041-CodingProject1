"""

Project 2 - Stage 3

"""

import heapq, argparse
from maze_decorator import MazeDecorator
from maze_walker import MazeWalker, MOVES
from maze_engine import MazeEngine


class MazeSolver:
    def __init__(self, filepath):
        self.decorator = MazeDecorator.from_json(filepath)
        self.grid = self.decorator.grid
        self.rows = self.decorator.rows
        self.cols = self.decorator.cols
        self.start, self.end = MazeEngine.find_endpoints(self.grid, (self.rows, self.cols))

    def solve(self, max_battery: int) -> list[str] | None:
        sr, sc = self.start
        pq: list[tuple[int, int, int, int]] = [(0, sr, sc, max_battery)]
        visited: set[tuple[int, int, int]] = set()
        came_from: dict[tuple[int, int, int], tuple[tuple[int, int, int], str]] = {}

        while pq:
            moves, r, c, battery = heapq.heappop(pq)

            if (r, c) == self.end:
                return self._reconstruct_path(came_from, (r, c, battery))

            state = (r, c, battery)
            if state in visited:
                continue
            visited.add(state)

            current_cell = self.grid[r][c].cell
            for direction, (dr, dc, wall_attr) in MOVES.items():
                if getattr(current_cell, wall_attr):
                    continue

                nr, nc = r + dr, c + dc
                if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                    continue

                target = self.grid[nr][nc]
                next_battery = battery - target.cost
                if next_battery < 0:
                    continue

                if target.is_charger:
                    next_battery = max_battery

                next_state = (nr, nc, next_battery)
                if next_state not in visited:
                    if next_state not in came_from:
                        came_from[next_state] = (state, direction)
                    heapq.heappush(pq, (moves + 1, nr, nc, next_battery))

        return None

    
    def _reconstruct_path(
        self,
        came_from: dict[tuple[int, int, int], tuple[tuple[int, int, int], str]],
        end_state: tuple[int, int, int],
    ) -> list[str]:
        route: list[str] = []
        state = end_state
        while state in came_from:
            prev_state, direction = came_from[state]
            route.append(direction)
            state = prev_state
        route.reverse()
        return route


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=str, default="decorated_maze")
    parser.add_argument("--battery", type=int, default=0)

    args = parser.parse_args()

    solver = MazeSolver(args.file)
    walker = MazeWalker(args.file)

    route = solver.solve(max_battery=args.battery)
    
    if route is None:
        print(f"Exit is unreachable with max_battery={args.battery}.")
    else:
        result = walker.verify(route, max_battery=args.battery)
        print(f"Route ({len(route)} moves): {''.join(route)}")
        print(f"Verification: {result.valid} — {result.reason} (battery left: {result.remaining_battery})")
        print(walker.paint_path(result.path))
