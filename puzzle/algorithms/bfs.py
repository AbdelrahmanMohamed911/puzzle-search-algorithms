import time
from collections import deque

from puzzle.result import SearchResult
from puzzle.state import State


def bfs_search(initial_state) -> SearchResult | None:
    start_time = time.perf_counter() 

    if initial_state.is_goal():   # start state is already the goal
            return SearchResult("bfs", True, initial_state.path(), 0, 0, 0, time.perf_counter() - start_time)        

    frontier = deque([initial_state])      # queue, FIFO
    in_frontier = {initial_state.board}    # set of board tuples
    explored = set()                 
    max_depth = 0             

    while frontier:
        state = frontier.popleft()           
        in_frontier.discard(state.board)  
        explored.add(state.board)       

        max_depth = max(max_depth, state.cost)

        for neighbor in state.get_neighbors():
            # push if not in (frontier U explored)
            if neighbor.board not in in_frontier and neighbor.board not in explored:
                if neighbor.is_goal():          # early goal test
                    return SearchResult(
                                    algorithm="bfs",
                                    solved=True,
                                    path=neighbor.path(),
                                    cost=neighbor.cost,
                                    nodes_expanded=len(explored),
                                    max_depth=max(max_depth, neighbor.cost),
                                    time_taken=time.perf_counter() - start_time
                    )
                frontier.append(neighbor)
                in_frontier.add(neighbor.board)

    return None  


# test
if __name__ == "__main__":
    for init in [(0, 1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 5, 3, 4, 0, 6, 7, 8), (8, 6, 7, 2, 5, 4, 3, 0, 1)]:
        result = bfs_search(State(init, None, None, 0))
        if result: 
            print(init, "-> cost", result.cost, "| expanded", result.nodes_expanded,
              "| max depth", result.max_depth, f"| {result.time_taken * 1000:.4f} ms")
        else: 
            print ("No solution found for", init)