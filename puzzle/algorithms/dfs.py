import time

from puzzle.result import SearchResult
from puzzle.state import State


def dfs_search(initial_state) -> SearchResult:
    start_time = time.perf_counter() 

    solved = False
    path = []
    cost = -1        # cost is -1 if no solution is found
    max_depth = 0

    if initial_state.is_goal():   # start state is already the goal
        solved = True
        path = initial_state.path()
        cost = 0    

    frontier = [initial_state]            # list of states, append = push, pop = pop from the end
    in_frontier = {initial_state.board}    # set of board tuples
    explored = set()                       # boards already expanded       

    while frontier and not solved:
        state = frontier.pop()                     # deepest state first
        in_frontier.discard(state.board)  
        explored.add(state.board)       

        max_depth = max(max_depth, state.cost)

        # reverse the order of neighbors to maintain the correct order (pop from the end)
        for neighbor in reversed(state.get_neighbors()):
            # push if not in (frontier U explored)
            if neighbor.board not in in_frontier and neighbor.board not in explored:
                if neighbor.is_goal():          # early goal test
                    solved = True
                    path = neighbor.path()  # get the path to the goal state
                    cost = neighbor.cost
                    max_depth = max(max_depth, neighbor.cost)
                    break

                frontier.append(neighbor)
                in_frontier.add(neighbor.board)

    return SearchResult(
        algorithm="dfs",
        solved=solved,
        path=path,
        cost=cost,
        nodes_expanded=len(explored),
        max_depth=max_depth,
        time_taken=time.perf_counter() - start_time
    )


# test
if __name__ == "__main__":
    for init in [(0, 1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 5, 3, 4, 0, 6, 7, 8), (8, 6, 7, 2, 5, 4, 3, 0, 1)]:
        result = dfs_search(State(init, None, None, 0))
        if result: 
            print(init, "-> cost", result.cost, "| expanded", result.nodes_expanded,
              "| max depth", result.max_depth, f"| {result.time_taken * 1000:.4f} ms")
        else: 
            print ("No solution found for", init)