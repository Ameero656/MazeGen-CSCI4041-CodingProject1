from maze_engine import MazeEngine
from models import DecoratedCell

class MazeWalker:

    def __init__(self, filepath: str):
        self.engine = MazeEngine.from_json(filepath)
        self.rows = self.engine.rows
        self.cols = self.engine.cols
        self.grid: list[list[DecoratedCell]] = [
            [DecoratedCell(cell=c, cost=1) for c in row]
            for row in self.engine.maze
        ]