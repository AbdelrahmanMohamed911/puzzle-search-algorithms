import random

GOAL = (0, 1, 2, 3, 4, 5, 6, 7, 8)

def is_solvable(board):
    # 3x3 puzzle is solvable iff the inversion count (ignoring 0) is even.
    tiles = [t for t in board if t != 0]
    inversions = sum(
        1
        for i in range(len(tiles))
        for j in range(i + 1, len(tiles))
        if tiles[i] > tiles[j]
    )
    return inversions % 2 == 0


def random_solvable_board():
    tiles = list(range(9))
    while True:
        random.shuffle(tiles)
        if is_solvable(tiles) and tuple(tiles) != GOAL:
            return tuple(tiles)