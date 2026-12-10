"""

Project 2 - Stage 2

"""

from maze_engine import MazeEngine

class MazeSolver:
    def __init__(self, filepath: str):
        self.maze: list[list[int]] = MazeEngine.from_json(filepath)
