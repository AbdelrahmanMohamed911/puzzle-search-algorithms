import tkinter as tk
from tkinter import ttk

from gui.board_view import BG


class InputPanel(ttk.LabelFrame):
    # initial state entry box and Set / Random buttons
    def __init__(self, parent, on_set, on_random):
        super().__init__(parent, text="Initial state")
        self.entry = ttk.Entry(self, width=28)
        self.entry.grid(row=0, column=0, columnspan=2, padx=6, pady=6, sticky="we")
        self.entry.bind("<Return>", lambda event: on_set())  # Enter acts like "Set"

        ttk.Button(self, text="Set", command=on_set).grid(
            row=1, column=0, padx=6, pady=(0, 6), sticky="we")
        ttk.Button(self, text="Random", command=on_random).grid(
            row=1, column=1, padx=6, pady=(0, 6), sticky="we")
        self.columnconfigure((0, 1), weight=1)  # two buttons share the width equally

    def get_text(self):
        return self.entry.get()

    def show_board(self, board):
        # write the board into the entry as "0,1,2,3,4,5,6,7,8"
        self.entry.delete(0, "end")
        self.entry.insert(0, ",".join(map(str, board)))


class AlgorithmPanel(ttk.LabelFrame):
    # algorithm dropdown and Solve / Run all buttons
    def __init__(self, parent, names, default, on_solve, on_solve_all):
        super().__init__(parent, text="Algorithm")
        self._var = tk.StringVar(value=default)
        ttk.Combobox(self, textvariable=self._var, values=list(names),
                     state="readonly").pack(fill="x", padx=6, pady=6)  # readonly so the user can only pick from the list

        row = tk.Frame(self)
        row.pack(fill="x", padx=6, pady=(0, 6))
        self._btn_solve = ttk.Button(row, text="Solve", command=on_solve)
        self._btn_solve.pack(side="left", expand=True, fill="x", padx=(0, 3))
        self._btn_all = ttk.Button(row, text="Run all", command=on_solve_all)
        self._btn_all.pack(side="left", expand=True, fill="x", padx=(3, 0))

    def selected(self):
        return self._var.get()

    def set_busy(self, busy):
        # disable both buttons while the worker thread is searching
        state = ["disabled"] if busy else ["!disabled"]
        self._btn_solve.state(state)
        self._btn_all.state(state)


class PlaybackBar(tk.Frame):
    # playback buttons and speed slider
    def __init__(self, parent, on_start, on_prev, on_play, on_next, on_end):
        super().__init__(parent, bg=BG)

        buttons = tk.Frame(self, bg=BG)
        buttons.pack()
        self._btn_play = ttk.Button(buttons, text="▶ Play", width=8, command=on_play)
        self._buttons = [
            ttk.Button(buttons, text="⏮", width=3, command=on_start),
            ttk.Button(buttons, text="◀", width=3, command=on_prev),
            self._btn_play,
            ttk.Button(buttons, text="▶", width=3, command=on_next),
            ttk.Button(buttons, text="⏭", width=3, command=on_end),
        ]
        for button in self._buttons:
            button.pack(side="left", padx=2)

        speed_row = tk.Frame(self, bg=BG)
        speed_row.pack()
        tk.Label(speed_row, text="Speed:", bg=BG).pack(side="left")
        self._speed = tk.Scale(
            speed_row, from_=1500, to=100, orient="horizontal", length=180,
            showvalue=False, bg=BG, highlightthickness=0,
        )
        self._speed.set(500)  # default delay is 500 ms per step
        self._speed.pack(side="left")
        tk.Label(speed_row, text="(ms/step)", bg=BG, fg="#666").pack(side="left")

    @property
    def delay_ms(self):
        # delay in milliseconds between steps
        return self._speed.get()

    def set_playing(self, playing):
        # toggle the Play button's label
        self._btn_play.config(text="⏸ Pause" if playing else "▶ Play")

    def set_enabled(self, enabled):
        # enable or disable all buttons
        state = ["!disabled"] if enabled else ["disabled"]
        for button in self._buttons:
            button.state(state)