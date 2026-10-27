def parse_board(text):
    # turn user input into a board tuple
    # accepts "1,2,5,3,4,0,6,7,8", "1 2 5 3 4 0 6 7 8" or "125340678"
    parts = text.replace(",", " ").split()
    if len(parts) == 1 and len(parts[0]) == 9:  # split compact form into characters
        parts = list(parts[0])
    try:
        board = tuple(int(p) for p in parts)
    except ValueError:
        raise ValueError("Use only the digits 0-8.")
    # check that the board is valid (contains each of 0-8 exactly once)
    if sorted(board) != list(range(9)):
        raise ValueError("The board must contain each of 0-8 exactly once.")
    return board


def board_to_string(board):
    # turn a board tuple into a string for display
    return "".join(map(str, board))