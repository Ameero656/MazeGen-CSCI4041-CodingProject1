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
    # terrain_cost: int = 1


class Maze:
    def __init__(self, size: tuple[int, int], start: tuple[int, int]) -> None:
        self.rows, self.cols = size
        self.reset_maze(start)

    def reset_maze(self, start: tuple[int, int]) -> None:
        self.maze = [
            [Cell() for _ in range(self.cols)]
            for _ in range(self.rows)
        ]
        
        self.maze[start[0]][start[1]].player = True

    def get_maze_str(self) -> str:
        # Top border
        lines = ["+" + "---+" * self.cols]

        for r in range(self.rows):
            row_str = "|"
            south_str = "+"

            for c in range(self.cols):
                cell = self.maze[r][c]
                token = TOKEN_TO_STR[PLAYER] if cell.player else TOKEN_TO_STR[OPEN]
                
                row_str += f" {token} "
                row_str += "|" if cell.east else " "
                south_str += "---+" if cell.south else "   +"

            lines.append(row_str)
            lines.append(south_str)

        return "\n".join(lines)


if __name__ == "__main__":
    maze = Maze((4, 5), (0, 0))  # (rows, cols)
    print(maze.get_maze_str())