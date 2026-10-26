from dataclasses import dataclass

from puzzle.board import GOAL

@dataclass
class State:
    board: tuple[int]
    parent: 'State | None'
    move: str | None
    cost: int

    def is_goal(self) -> bool:
        return self.board == GOAL

    def get_neighbors(self) -> list['State']:
        neighbors = []
        zero_index = self.board.index(0)
        row, col = divmod(zero_index, 3)

        # possible moves: (row_offset, col_offset, move_name)
        moves = [
            (-1, 0, 'up'),
            (1, 0, 'down'),
            (0, -1, 'left'),
            (0, 1, 'right')
        ]

        for row_offset, col_offset, move in moves:
            new_row = row + row_offset
            new_col = col + col_offset
            if 0 <= new_row < 3 and 0 <= new_col < 3:
                new_zero_index = new_row * 3 + new_col

                new_board = list(self.board)
                new_board[zero_index] = new_board[new_zero_index]
                new_board[new_zero_index] = 0

                neighbors.append(State(tuple(new_board), self, move, self.cost + 1))

        return neighbors

    def path(self) -> list['State']:
        path = []
        current = self
        while current:
            path.append(current)
            current = current.parent
        return path[::-1]