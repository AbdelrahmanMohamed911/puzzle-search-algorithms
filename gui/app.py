import os
import sys
import tkinter as tk
from tkinter import messagebox

# make the project root importable so gui and puzzle packages resolve
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.board_view import BG, BoardView
from gui.controls import AlgorithmPanel, InputPanel, PlaybackBar
from gui.results import ComparisonTable, PathList, ResultPanel
from gui.utils import parse_board
from gui.worker import SolverWorker
from puzzle.board import GOAL, is_solvable, random_solvable_board
from puzzle.algorithms.registry import ALGORITHMS

class PuzzleApp:
    DEFAULT_BOARD = (1, 2, 5, 3, 4, 0, 6, 7, 8)
    DEFAULT_ALGORITHM = "BFS"
    POLL_MS = 100 # milliseconds between polling the worker thread for messages

    def __init__(self, root):
        self.root = root
        root.title("8-Puzzle Solver")
        root.configure(bg=BG)
        root.resizable(False, False)

        # state
        self.board = self.DEFAULT_BOARD           # current initial state
        self.solvable = is_solvable(self.board)   # computed once per board, in _set_initial
        self.path_boards = []                     # boards along the shown solution
        self.path_moves = []                      # move names along the shown solution
        self.step = 0                             # index into path_boards
        self.playing = False                      # playback state
        self.results = {}                         # algorithm name -> SearchResult
        self.worker = SolverWorker()              # background thread that runs the search algorithms
        self._after_id = None                     # after() id for the playback timer
        self._last_error = None                   # last error message from the worker thread

        self._build_ui()
        self.input_panel.show_board(self.board)
        self.board_view.draw(self.board)
        self.root.after(self.POLL_MS, self._poll_worker)  # start the polling loop

    # -------------------------------layout-------------------------------
    def _build_ui(self):
        # two columns: left contains board and controls, right contains results
        left = tk.Frame(self.root, bg=BG)
        left.grid(row=0, column=0, padx=12, pady=12, sticky="n")
        right = tk.Frame(self.root, bg=BG)
        right.grid(row=0, column=1, padx=(0, 12), pady=12, sticky="n")

        # left column: board, playback, inputs
        self.board_view = BoardView(left)
        self.board_view.pack()
        self.step_label = tk.Label(left, text="Step 0 / 0", bg=BG, font=("Segoe UI", 11, "bold"))
        self.step_label.pack(pady=(6, 0))
        self.move_label = tk.Label(left, text="", bg=BG, font=("Segoe UI", 10))
        self.move_label.pack()

        self.playback = PlaybackBar(
            left, on_start=self.go_start, on_prev=self.prev_step,
            on_play=self.toggle_play, on_next=self.next_step, on_end=self.go_end,
        )
        self.playback.pack(pady=6)
        self.playback.set_enabled(False)  # block playback buttons until a solution is found

        self.input_panel = InputPanel(left, on_set=self.on_set, on_random=self.on_random)
        self.input_panel.pack(fill="x", pady=(10, 0))

        self.algo_panel = AlgorithmPanel(
            left, list(ALGORITHMS), self.DEFAULT_ALGORITHM,
            on_solve=self.solve_selected, on_solve_all=self.solve_all,
        )
        self.algo_panel.pack(fill="x", pady=(10, 0))

        self.status = tk.Label(left, text="Ready.", bg=BG, fg="#555",
                               wraplength=BoardView.SIZE, justify="left")
        self.status.pack(pady=(8, 0), anchor="w")

        # right column: results
        self.result_panel = ResultPanel(right)
        self.result_panel.pack(fill="x")
        self.path_list = PathList(right, on_select=self._on_path_select)
        self.path_list.pack(fill="x", pady=(10, 0))
        self.table = ComparisonTable(right, on_open=self._on_open_result)
        self.table.pack(fill="x", pady=(10, 0))

    # -------------------------------initial state-------------------------------
    def _read_board(self):
        # parse the entry box, returns None and shows an error if the text is invalid.
        try:
            return parse_board(self.input_panel.get_text())
        except ValueError as e:
            messagebox.showerror("Invalid state", str(e))
            return None

    def on_set(self):
        # "Set" button to apply the typed board
        board = self._read_board()
        if board is not None:
            self._set_initial(board)

    def on_random(self):
        # "Random" button to pick a random board that is guaranteed solvable
        self._set_initial(random_solvable_board())

    def _set_initial(self, board):
        # reset everything (playback, results, widgets) for a new initial board
        self._stop_play() 
        self.board = board
        self.solvable = is_solvable(board)
        self.path_boards, self.path_moves, self.step = [], [], 0
        self.results.clear()

        self.input_panel.show_board(board)
        self.board_view.draw(board)
        self.result_panel.clear()
        self.path_list.clear()
        self.table.clear()
        self.step_label.config(text="Step 0 / 0")
        self.move_label.config(text="")
        self.status.config(text="Initial state set." if self.solvable
                           else "Initial state set. Note: this board is unsolvable.")
        self.playback.set_enabled(False)

    # -------------------------------solving------------------------------- 
    def solve_selected(self):
        # "Solve" button to run the algorithm chosen in the dropdown
        self._start_solving([self.algo_panel.selected()])

    def solve_all(self):
        # "Run all" button to run every registered algorithm for comparison
        self._start_solving(list(ALGORITHMS))

    def _start_solving(self, names):
        if self.worker.busy:              # ignore clicks while a search is running
            return
        board = self._read_board()
        if board is None:
            return
        if board != self.board:           # user typed a new state but didn't press Set
            self._set_initial(board)

        if not self.solvable:             # parity check says no solution: don't search
            messagebox.showwarning(
                "Unsolvable",
                "This board has no solution (odd number of inversions).\n"
                "Please enter a different board or press Random.")
            self.status.config(text="Board is unsolvable. No search was run.")
            return

        self._last_error = None
        self.algo_panel.set_busy(True)    # disable buttons until the worker finishes
        self.status.config(text="Solving: " + ", ".join(names) + " ...")
        self.worker.start(names, self.board)

    def _poll_worker(self):
        # called every POLL_MS ms to check for messages from the worker thread
        for msg in self.worker.drain():
            if msg.kind == "result":
                self._on_result(msg)
            elif msg.kind == "error":
                self._on_error(msg)
            elif msg.kind == "done":
                self.algo_panel.set_busy(False)
                self.status.config(text=self._last_error or "Done.")
        self.root.after(self.POLL_MS, self._poll_worker)  # reschedule itself

    def _on_result(self, msg):
        # add the result to the table and display it if solved
        self.table.set_result(msg.name, msg.result)
        if msg.result.solved:
            self.results[msg.name] = msg.result
            self._show_result(msg.name, msg.result)
        else:
            # no path to replay
            self.result_panel.show(msg.name, msg.result)

    def _on_error(self, msg):
        # an algorithm raised an exception; mark its row and remember the message
        self.table.set_error(msg.name)
        self._last_error = f"{msg.name} failed: {msg.error}"
        self.status.config(text=self._last_error)

    def _on_open_result(self, name):
        # double click on a row in the comparison table
        if name in self.results:
            self._show_result(name, self.results[name])

    def _show_result(self, name, result):
        # load a solved result into the stats panel, path list and board view
        self._stop_play()
        self.result_panel.show(name, result)
        self.path_boards = [s.board for s in result.path]
        self.path_moves = [s.move for s in result.path]
        self.path_list.load(self.path_boards, self.path_moves)
        self.step = 0
        self.playback.set_enabled(len(self.path_boards) > 1)
        self._render_step()

    # -------------------------------playback------------------------------- 
    def _render_step(self):
        # draw the board for the current step and update labels / path list
        if not self.path_boards:
            return
        board = self.path_boards[self.step]
        moved_tile = None

        if self.step == 0:
            text = "Initial state"
        else:
            previous = self.path_boards[self.step - 1]
            # the tile that moved now sits where the blank used to be
            moved_tile = previous[board.index(0)]
            text = f"Blank moved {self.path_moves[self.step]} (tile {moved_tile})"
        if board == GOAL:
            text += "  ✔ Goal reached"

        self.board_view.draw(board, moved_tile)
        self.step_label.config(text=f"Step {self.step} / {len(self.path_boards) - 1}")
        self.move_label.config(text=text)
        self.path_list.select(self.step)

    def next_step(self):
        # advance one step and stops autoplay when the end is reached
        if self.step < len(self.path_boards) - 1:
            self.step += 1
            self._render_step()
        else:
            self._stop_play()

    def prev_step(self):
        # go back one step and stops autoplay if it was running
        self._stop_play()
        if self.step > 0:
            self.step -= 1
            self._render_step()

    def go_start(self):
        self._stop_play()
        self.step = 0
        self._render_step()

    def go_end(self):
        self._stop_play()
        if self.path_boards:
            self.step = len(self.path_boards) - 1
            self._render_step()

    def toggle_play(self):
        # Play/Pause button
        if self.playing:
            self._stop_play()
            return
        if not self.path_boards:
            return
        if self.step >= len(self.path_boards) - 1:   # replay from the beginning if at the end
            self.step = 0
            self._render_step()
        self.playing = True
        self.playback.set_playing(True)
        self._tick()

    def _tick(self):
        # autoplay loop: step forward, then reschedule using the speed slider's delay
        if not self.playing:
            return
        if self.step >= len(self.path_boards) - 1:
            self._stop_play()
            return
        self.next_step()
        self._after_id = self.root.after(self.playback.delay_ms, self._tick)

    def _stop_play(self):
        # pause autoplay and cancel any pending timer callback
        self.playing = False
        self.playback.set_playing(False)
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _on_path_select(self, index):
        # user clicked a line in the path list
        if self.path_boards and index != self.step:
            self._stop_play()
            self.step = index
            self._render_step()


def main():
    root = tk.Tk()
    PuzzleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()