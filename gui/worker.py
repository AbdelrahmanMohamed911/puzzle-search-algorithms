import queue
import threading
from dataclasses import dataclass

from puzzle.algorithms.registry import ALGORITHMS
from puzzle.state import State


@dataclass
class SolverMessage:
    # message sent from the worker thread to the GUI thread
    kind: str                 # "result", "error" or "done"
    name: str | None = None   # algorithm name
    result: object = None     # SearchResult (solved or not) for kind == "result"
    error: str | None = None


class SolverWorker:
    # runs searches off the main thread so the GUI stays responsive
    def __init__(self):
        self._messages = queue.Queue()  # thread-safe queue of SolverMessage objects
        self.busy = False

    def start(self, names, board):
        # run the named algorithms one after another on board in a thread
        self.busy = True
        # run the thread as a daemon so it doesn't block the program from exiting
        threading.Thread(target=self._run, args=(names, board), daemon=True).start()

    def drain(self):
        # return all messages produced since the last call
        messages = []
        try:
            while True:
                msg = self._messages.get_nowait()
                if msg.kind == "done":
                    self.busy = False  # reset on the GUI thread, once "done" is consumed
                messages.append(msg)
        except queue.Empty:
            pass
        return messages

    def _run(self, names, board):
        # thread body: a failure in one algorithm doesn't stop the others
        for name in names:
            try:
                # each search starts from a root State
                result = ALGORITHMS[name](State(board, None, None, 0))
                if result is None:
                    raise TypeError(f"{name} returned None instead of a SearchResult")
                self._messages.put(SolverMessage("result", name, result))
            except Exception as e:
                self._messages.put(SolverMessage("error", name, error=repr(e)))
        self._messages.put(SolverMessage("done"))