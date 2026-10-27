import tkinter as tk

from puzzle.board import GOAL

BG = "#f4f5f7"                 # window background
BOARD_BG = "#37474f"           # gap color between tiles
EMPTY_TILE = "#dfe3e8"         # the blank square
TILE_IN_PLACE = "#43a047"      # tile already in its goal position
TILE_OUT_OF_PLACE = "#1e88e5"  # tile not yet in its goal position
TILE_JUST_MOVED = "#fb8c00"    # tile that moved in the last step


class BoardView(tk.Canvas):
    TILE = 100                          # tile side length in pixels
    PAD = 10                            # gap between tiles and around the edge
    SIZE = TILE * 3 + PAD * 4           # total canvas width/height

    def __init__(self, parent):
        super().__init__(
            parent, width=self.SIZE, height=self.SIZE,
            bg=BOARD_BG, highlightthickness=0,
        )

    def draw(self, board, moved_tile=None):
        self.delete("all")  # clear the previous frame
        for index, tile in enumerate(board):
            # convert the board  flat tuple of index to (row, col) and pixel bounds
            row, col = divmod(index, 3)
            x0 = self.PAD + col * (self.TILE + self.PAD)
            y0 = self.PAD + row * (self.TILE + self.PAD)
            x1, y1 = x0 + self.TILE, y0 + self.TILE

            if tile == 0:  # draw the 0 tile as a blank rectangle
                self.create_rectangle(x0, y0, x1, y1, fill=EMPTY_TILE, outline="")
                continue

            # priority: just moved > already correct > misplaced
            if tile == moved_tile:
                color = TILE_JUST_MOVED
            elif GOAL[index] == tile:
                color = TILE_IN_PLACE
            else:
                color = TILE_OUT_OF_PLACE

            self.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            self.create_text(
                (x0 + x1) / 2, (y0 + y1) / 2, text=str(tile),
                fill="white", font=("Segoe UI", 36, "bold"),
            )