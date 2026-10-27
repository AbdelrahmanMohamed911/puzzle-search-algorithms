import tkinter as tk
from tkinter import ttk

from gui.utils import board_to_string


class ResultPanel(ttk.LabelFrame):
    # key table showing the stats of one algorithm run
    FIELDS = ["Algorithm", "Solved", "Path cost", "Nodes expanded", "Search depth", "Running time"]

    def __init__(self, parent):
        super().__init__(parent, text="Result")
        self._vars = {}  # stores the display variable for each result field
        for row, field in enumerate(self.FIELDS):
            tk.Label(self, text=field + ":", anchor="w", width=16).grid(
                row=row, column=0, padx=6, pady=1, sticky="w")
            var = tk.StringVar(value="-")
            tk.Label(self, textvariable=var, anchor="w", font=("Segoe UI", 10, "bold")).grid(
                row=row, column=1, sticky="w")
            self._vars[field] = var

    def clear(self):
        for var in self._vars.values():
            var.set("-")

    def show(self, name, result):
        t = result.time_taken
        self._vars["Algorithm"].set(name)
        self._vars["Solved"].set("Yes" if result.solved else "No solution")
        self._vars["Path cost"].set(str(result.cost) if result.solved else "-")
        self._vars["Nodes expanded"].set(str(result.nodes_expanded))
        self._vars["Search depth"].set(str(result.max_depth))
        self._vars["Running time"].set(f"{t:.4f} s" if t is not None else "-")


class PathList(ttk.LabelFrame):
    # scrollable list of every state on the solution path
    def __init__(self, parent, on_select):
        super().__init__(parent, text="Path to goal (step, move, board - click to jump)")
        self._on_select = on_select
        self._listbox = tk.Listbox(self, height=10, width=44,
                                   font=("Consolas", 10), exportselection=False)
        scrollbar = ttk.Scrollbar(self, command=self._listbox.yview)
        self._listbox.configure(yscrollcommand=scrollbar.set)
        self._listbox.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)
        scrollbar.pack(side="left", fill="y", pady=6, padx=(0, 6))
        self._listbox.bind("<<ListboxSelect>>", self._handle_select)

    def clear(self):
        # clear the current list of boards and moves
        self._listbox.delete(0, "end")

    def load(self, boards, moves):
        # one line per step: index, move name, board as a 9-digit string
        self.clear()
        for i, (board, move) in enumerate(zip(boards, moves)):
            label = "start" if i == 0 else move
            self._listbox.insert("end", f"{i:>3}. {label:<6} {board_to_string(board)}")

    def select(self, index):
        # highlight the current shown board in the listbox and scroll to it if necessary
        self._listbox.selection_clear(0, "end")
        self._listbox.selection_set(index)
        self._listbox.see(index)

    def _handle_select(self, _event):
        # call the callback with the index of the selected step
        selection = self._listbox.curselection()
        if selection:
            self._on_select(selection[0])


class ComparisonTable(ttk.LabelFrame):
    # one row per algorithm so results can be compared side by side
    COLUMNS = (
        ("algo", "Algorithm", 120),
        ("solved", "Solved", 50),
        ("cost", "Cost", 50),
        ("nodes", "Nodes", 70),
        ("depth", "Depth", 50),
        ("time", "Time (s)", 70),
    )

    def __init__(self, parent, on_open):
        super().__init__(parent, text="Comparison (double-click to replay)")
        self._on_open = on_open
        self._tree = ttk.Treeview(self, columns=[c[0] for c in self.COLUMNS],
                                  show="headings", height=5)
        for key, heading, width in self.COLUMNS:
            self._tree.heading(key, text=heading)
            self._tree.column(key, width=width, anchor="center")
        self._tree.pack(padx=6, pady=6)
        self._tree.bind("<Double-1>", self._handle_double_click)

    def clear(self):
        # remove all rows from the comparison table
        for row in self._tree.get_children():
            self._tree.delete(row)

    def set_result(self, name, result):
        values = (
            name,
            "Yes" if result.solved else "No",
            result.cost if result.solved else "-",
            result.nodes_expanded,
            result.max_depth,
            f"{result.time_taken:.4f}",
        )
        self._set_row(name, values)

    def set_error(self, name):
        self._set_row(name, (name, "error", "-", "-", "-", "-"))

    def _set_row(self, name, values):
        # replace any existing row for this algorithm, then add the new one
        for row in self._tree.get_children():
            if self._tree.item(row, "values")[0] == name:
                self._tree.delete(row)
        self._tree.insert("", "end", values=values)

    def _handle_double_click(self, _event):
        # show the path for the algorithm that was double-clicked in the table
        selection = self._tree.selection()
        if selection:
            self._on_open(self._tree.item(selection[0], "values")[0])