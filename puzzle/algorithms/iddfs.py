import time

from puzzle.result import SearchResult
from puzzle.state import State


def iddfs_search(initial_state) -> SearchResult:
    start_time = time.perf_counter() 

    solved = False
    path = []
    cost = -1

    if initial_state.is_goal():   # start state is already the goal
        solved = True
        path = initial_state.path()
        cost = 0       

    nodes_expanded = 0   # counted across all iterations (re-expansions included)              
    max_depth = 0         
    limit = 0    

    prev_seen = -1 # number of unique boards seen in the previous iteration

    while not solved:
        limit += 1

        frontier = [initial_state]            # list of states, append = push, pop = pop from the end
        best_depth = {initial_state.board: 0}    # dict has cheapest depth at which each board was seen this iteration
        cutoff = False                           # did the depth limit cut off any branch?

        while frontier and not solved:
            state = frontier.pop()          

            if best_depth[state.board] < state.cost:    # a better path to this board was already found 
                continue 

            nodes_expanded += 1

            # reverse the order of neighbors to maintain the correct order (pop from the end)
            for neighbor in reversed(state.get_neighbors()):
                if neighbor.is_goal():          # early goal test
                    solved = True
                    path = neighbor.path()
                    cost = neighbor.cost
                    max_depth = max(max_depth, neighbor.cost)
                    break

                if neighbor.board in best_depth and neighbor.cost >= best_depth[neighbor.board]:
                    continue

                max_depth = max(max_depth, neighbor.cost)
                if neighbor.cost < limit:
                    best_depth[neighbor.board] = neighbor.cost
                    frontier.append(neighbor)

                else:
                    cutoff = True

        if not cutoff and not solved:        # no solution exists    
            break 

        if len(best_depth) == prev_seen:     # no new boards were seen this iteration
            break
        prev_seen = len(best_depth)

    return SearchResult(
        algorithm="iddfs",
        solved=solved,
        path=path,
        cost=cost,
        nodes_expanded=nodes_expanded,
        max_depth=max_depth,
        time_taken=time.perf_counter() - start_time
    )

# test
if __name__ == "__main__":
    for init in [(0, 1, 2, 3, 4, 5, 6, 7, 8), (1, 2, 5, 3, 4, 0, 6, 7, 8), (8, 6, 7, 2, 5, 4, 3, 0, 1)]:
        result = iddfs_search(State(init, None, None, 0))
        if result: 
            print(init, "-> cost", result.cost, "| expanded", result.nodes_expanded,
              "| max depth", result.max_depth, f"| {result.time_taken * 1000:.4f} ms")
        else: 
            print ("No solution found for", init)