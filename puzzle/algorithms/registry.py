from puzzle.algorithms.astar import astar_search
from puzzle.algorithms.bfs import bfs_search
from puzzle.algorithms.dfs import dfs_search
from puzzle.algorithms.iddfs import iddfs_search
from puzzle.heuristics import euclidean_heuristic, manhattan_heuristic


ALGORITHMS = {
    "BFS": bfs_search,
    "DFS": dfs_search,
    "Iterative DFS": iddfs_search,
    "A* (Manhattan)": lambda state: astar_search(state, manhattan_heuristic),
    "A* (Euclidean)": lambda state: astar_search(state, euclidean_heuristic),
}