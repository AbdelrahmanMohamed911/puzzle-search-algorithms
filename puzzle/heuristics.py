def euclidean_heuristic(state):
    cost = 0
    for index, tile in enumerate(state.board):
        if tile == 0:
            continue
        row, col = divmod(index, 3)
        goal_row, goal_col = divmod(tile, 3)
        cost += ((row - goal_row) ** 2 + (col - goal_col) ** 2) ** 0.5
    return cost         

def manhattan_heuristic(state):
    cost = 0
    for index, tile in enumerate(state.board):
        if tile == 0:
            continue
        row, col = divmod(index, 3)
        goal_row, goal_col = divmod(tile, 3)
        cost += abs(row - goal_row) + abs(col - goal_col)
    return cost