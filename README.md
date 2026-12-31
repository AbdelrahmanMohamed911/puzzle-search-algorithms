# 8-Puzzle Solver & Search Algorithm Visualizer

A Python desktop application and search library for solving the 8-puzzle (3×3 sliding tile puzzle) and comparing uninformed and heuristic search algorithms side by side. Built entirely with the Python standard library and Tkinter.

## Features

- **5 Search Configurations**: Compare BFS, DFS, Iterative Deepening DFS (IDDFS), and A* (Manhattan & Euclidean heuristics) through a unified registry and `SearchResult` format.
- **Interactive Tkinter GUI**: Color-coded 3×3 board view (in-place, misplaced, and last-moved tiles), custom board input (`1,2,5,3,4,0,6,7,8`, space-separated, or `125340678`), and random solvable board generation.
- **Step-by-Step Playback**: Step forward/backward, jump to any move in the solution list, or autoplay with an adjustable speed slider (100–1500 ms/step).
- **Side-by-Side Comparison**: Run all algorithms on the same board and compare `Solved`, `Cost`, `Nodes`, `Depth`, and `Time (s)`. Double-click any row to replay its path.
- **Responsive UI**: Executes searches on a background worker thread communicating with the UI via a thread-safe `queue.Queue`.
- **Solvability Check**: Validates initial states using inversion-count parity before running a search (goal state: `(0, 1, 2, 3, 4, 5, 6, 7, 8)`, where `0` is the blank tile).

## Algorithms

| Algorithm | Data Structure | Optimal | Notes |
| --- | --- | :---: | --- |
| **BFS** | FIFO queue (`deque`) | Yes | Expands shallowest states first; early goal test |
| **DFS** | LIFO stack (`list`) | No | Explores deepest states first with frontier/explored cycle checks |
| **Iterative DFS** | Depth-limited stack | Yes | Incrementing depth limit with per-iteration `best_depth` pruning; counts re-expansions |
| **A\* (Manhattan)** | Min-heap (`heapq`) | Yes | `f = g + h` using sum of Manhattan distances; goal tested on pop |
| **A\* (Euclidean)** | Min-heap (`heapq`) | Yes | `f = g + h` using sum of Euclidean distances; goal tested on pop |

## Requirements

- **Python 3.10+** (uses modern union type hints)
- **Tkinter** (included with standard Python installers on Windows/macOS; on some Linux distros install `python3-tk`)
- No third-party packages required

## Getting Started

```bash
git clone https://github.com/AbdelrahmanMohamed911/puzzle-search-algorithms.git
cd puzzle-search-algorithms

# Launch the GUI
python gui/app.py
```

You can also run it as a module:

```bash
python -m gui.app
```

Or run individual algorithm smoke tests from the project root:

```bash
python -m puzzle.algorithms.bfs
python -m puzzle.algorithms.dfs
python -m puzzle.algorithms.iddfs
python -m puzzle.algorithms.astar
```

## Project Structure

```text
puzzle-search-algorithms/
├── puzzle/
│   ├── board.py            # Goal state, inversion parity check, random solvable board
│   ├── state.py            # State dataclass, neighbor generation, path reconstruction
│   ├── result.py           # SearchResult dataclass for uniform metrics
│   ├── heuristics.py       # Manhattan and Euclidean heuristics
│   └── algorithms/
│       ├── bfs.py          # Breadth-First Search
│       ├── dfs.py          # Depth-First Search
│       ├── iddfs.py        # Iterative Deepening DFS
│       ├── astar.py        # A* Search
│       └── registry.py     # ALGORITHMS registry used by the GUI
└── gui/
    ├── app.py              # Main Tkinter application and playback controller
    ├── board_view.py       # Color-coded 3×3 canvas renderer
    ├── controls.py         # Input, algorithm selector, and playback panels
    ├── results.py          # Metrics panel, clickable path list, comparison table
    ├── worker.py           # Background thread worker + message queue
    └── utils.py            # Input parsing and board formatting helpers
```

## Extending

To add a new search algorithm, return a `SearchResult` instance accepting an initial `State` and register it in `puzzle/algorithms/registry.py`. It will automatically appear in the GUI dropdown and comparison table.
