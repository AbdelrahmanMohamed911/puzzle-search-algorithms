import heapq
import time

from puzzle.heuristics import manhattan_heuristic
from puzzle.result import SearchResult
from puzzle.state import State

def astar_search(initial_state, heuristics_func) -> SearchResult:
    start_time = time.perf_counter()
    
    frontier = []         # priority queue ordered by f = g + h
    counter = 0           # tie-breaker for states with the same f value, to ensure a consistent order in the priority queue

    solved = False
    path = []
    cost = -1             # cost is -1 if no solution is found
    max_depth = 0

    heapq.heappush(frontier, (heuristics_func(initial_state), counter, initial_state))

    g_cost = {initial_state.board: 0}         # cheapest known cost to reach each board

    explored = set()                          # boards already expanded

    while frontier:
        _, _, state = heapq.heappop(frontier)      # lowest f first

        if state.board in explored:       # stale duplicate entry, skip it
            continue

        if state.is_goal():               # goal test when popped, so the path is optimal
            solved = True   
            path = state.path()     # get the path to goal state
            cost = state.cost
            break

        explored.add(state.board)

        for neighbor in state.get_neighbors():
            if neighbor.board in explored:
                continue
            # push only if the board is new or this path is cheaper
            elif neighbor.board not in g_cost or neighbor.cost < g_cost[neighbor.board]:
                g_cost[neighbor.board] = neighbor.cost
                max_depth = max(max_depth, neighbor.cost)
                total_cost = neighbor.cost + heuristics_func(neighbor)     # f = g + h
                counter += 1
                heapq.heappush(frontier, (total_cost, counter, neighbor))

    return SearchResult(
        algorithm="A*",
        solved=solved,
        path=path,
        cost=cost,
        nodes_expanded=len(explored),
        max_depth=max_depth,
        time_taken=time.perf_counter() - start_time
    )

#test
if __name__ == "__main__":
    initial_state = State((1, 2, 5, 3, 4, 0, 6, 7, 8), None, None, 0)
    result = astar_search(initial_state, manhattan_heuristic)
    if result:
        print(f"Algorithm: {result.algorithm}")
        print(f"Solved: {result.solved}")
        print(f"Path: {[state.board for state in result.path]}")
        print(f"Cost: {result.cost}")
        print(f"Nodes Expanded: {result.nodes_expanded}")
        print(f"Max Depth: {result.max_depth}")
        print(f"Time Taken: {result.time_taken}")
    else:
        print("No solution found.")
