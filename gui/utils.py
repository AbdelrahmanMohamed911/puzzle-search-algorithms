def parse_board(text):
    # turn user input into a board tuple
    parts = text.replace(",", " ").split()
    if len(parts) == 1 and len(parts[0]) == 9:
        parts = list(parts[0])
    try:
        board = tuple(int(p) for p in parts)
    except ValueError:
        raise ValueError("Use only the digits 0-8.")
    if sorted(board) != list(range(9)):
        raise ValueError("The board must contain each of 0-8 exactly once.")
    return board


def board_to_string(board):
    # turn a board tuple into a string for display
    return "".join(map(str, board))