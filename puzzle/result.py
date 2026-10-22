from dataclasses import dataclass

from .state import State

@dataclass
class SearchResult:
    algorithm: str
    solved: bool
    path: list[State]
    cost: int
    nodes_expanded: int
    max_depth: int
    time_taken: float | None