import queue
import threading
from dataclasses import dataclass

from puzzle.algorithms.registry import ALGORITHMS
from puzzle.state import State


@dataclass
class SolverMessage:
    kind: str                 # "result", "error" or "done"
    name: str | None = None   # algorithm name
    result: object = None     # SearchResult (solved or not) for kind == "result"
    error: str | None = None


class SolverWorker:
    def __init__(self):
        self._messages = queue.Queue()
        self.busy = False

    def start(self, names, board):
        # run the named algorithms one after another on board in a thread
        self.busy = True
        threading.Thread(target=self._run, args=(names, board), daemon=True).start()

    def drain(self):
        # return all messages produced since the last call
        messages = []
        try:
            while True:
                msg = self._messages.get_nowait()
                if msg.kind == "done":
                    self.busy = False
                messages.append(msg)
        except queue.Empty:
            pass
        return messages

    def _run(self, names, board):
        for name in names:
            try:
                result = ALGORITHMS[name](State(board, None, None, 0))
                if result is None:
                    raise TypeError(f"{name} returned None instead of a SearchResult")
                self._messages.put(SolverMessage("result", name, result))
            except Exception as e:
                self._messages.put(SolverMessage("error", name, error=repr(e)))
        self._messages.put(SolverMessage("done"))