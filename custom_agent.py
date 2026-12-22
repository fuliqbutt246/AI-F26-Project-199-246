"""Your own agent! Change NAME and write your own choose_move.

choose_move(grid, pos) gets the map (a list of lists of characters) and the agent's
position (row, col). It must return the next cell (row, col) one step up, down, left
or right. A cell is: '#' wall, '.' empty, 'V' victim, 'F' fire.
"""
NAME = "Greedy"


def choose_move(grid, pos):
    r, c = pos
    victims = [(vr, vc) for vr, row in enumerate(grid) for vc, ch in enumerate(row) if ch == "V"]
    moves = [(r + dr, c + dc) for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]
             if grid[r + dr][c + dc] != "#"]
    safe = [m for m in moves if grid[m[0]][m[1]] != "F"] or moves
    if not victims:
        return safe[0]
    target = min(victims, key=lambda v: abs(v[0] - r) + abs(v[1] - c))
    # go to the safe neighbour that is closest (straight line) to the nearest victim
    return min(safe, key=lambda m: abs(m[0] - target[0]) + abs(m[1] - target[1]))
