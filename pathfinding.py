# ============================================================
# pathfinding.py — BFS (Breadth-First Search) AI Pathfinding
#
# BFS is a graph-search algorithm that explores all neighbour
# cells level by level until it finds the target.  It is
# GUARANTEED to return the shortest path in an unweighted grid.
#
# How it works (viva explanation):
#   1. Start from the enemy's current grid cell.
#   2. Push it into a queue (FIFO data structure).
#   3. Pop the front cell, check if it is the player's cell.
#   4. If yes → trace back the path and return the first step.
#   5. If no  → add all walkable (non-wall) neighbours to queue.
#   6. Repeat until the player is found or no path exists.
#
# Time complexity : O(V + E)  where V = cells, E = edges
# Space complexity: O(V)
# ============================================================

from collections import deque   # deque gives O(1) popleft()


def bfs(maze_grid, start, goal):
    """
    Find the shortest path from 'start' to 'goal' through the maze.

    Parameters
    ----------
    maze_grid : list[list[int]]
        2-D grid where  0 = open path,  1 = wall
    start : tuple (row, col)
        Enemy's current grid position
    goal  : tuple (row, col)
        Player's current grid position

    Returns
    -------
    tuple (row, col)  — the NEXT cell the enemy should move to,
                        or  'start'  if no path is found.
    """

    # Edge-case: enemy is already on the player
    if start == goal:
        return start

    rows = len(maze_grid)
    cols = len(maze_grid[0])

    # visited keeps track of cells we have already explored
    visited = set()
    visited.add(start)

    # Each queue entry is (current_cell, path_so_far)
    # path_so_far is the list of cells from start to current
    queue = deque()
    queue.append((start, [start]))

    # The 4 directions an enemy can move: up, down, left, right
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while queue:
        current, path = queue.popleft()

        for dr, dc in directions:
            nr, nc = current[0] + dr, current[1] + dc

            # Boundary check
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue

            neighbour = (nr, nc)

            # Skip walls and already-visited cells
            if maze_grid[nr][nc] == 1:
                continue
            if neighbour in visited:
                continue

            new_path = path + [neighbour]

            # Goal reached — return the FIRST step after start
            if neighbour == goal:
                if len(new_path) >= 2:
                    return new_path[1]   # first move toward player
                return start             # already adjacent

            visited.add(neighbour)
            queue.append((neighbour, new_path))

    # No path found — stay put
    return start
