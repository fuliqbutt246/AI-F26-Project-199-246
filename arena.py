"""Rescue Arena - game logic (no graphics). Used by main.py and benchmark.py."""
import heapq
import importlib.util
import os
import random
from collections import deque

MAX_STEPS = 400
FIRE_EVERY = 8   # a new fire appears next to existing fire every N steps
FIRE_COST = 6    # one step (1) plus the fire penalty (5)


# ---------------------------------------------------------------- map helpers
def load_map(path):
    with open(path) as f:
        return [list(line.rstrip("\n")) for line in f if line.strip()]


def find_start(grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "A":
                grid[r][c] = "."
                return (r, c)
    raise ValueError("No start cell 'A' found in the map")


def neighbors(grid, pos):
    r, c = pos
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] != "#":
            yield (nr, nc)


def count_victims(grid):
    return sum(row.count("V") for row in grid)


def make_fire_schedule(grid, start, seed):
    """Decide in advance where new fires appear, so every agent faces the same fire."""
    rng = random.Random(seed)
    fire = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "F"}
    schedule = {}
    if not fire:
        return schedule
    for step in range(FIRE_EVERY, MAX_STEPS + 1, FIRE_EVERY):
        options = set()
        for cell in fire:
            for nxt in neighbors(grid, cell):
                if nxt not in fire and nxt != start:
                    options.add(nxt)
        if not options:
            break
        chosen = rng.choice(sorted(options))
        fire.add(chosen)
        schedule[step] = chosen
    return schedule


# ----------------------------------------------------------------- searching
def first_step_to_nearest_victim(grid, start, avoid_fire):
    """Breadth-first search: next cell on the shortest path to a victim."""
    queue = deque([start])
    came_from = {start: None}
    while queue:
        cur = queue.popleft()
        if grid[cur[0]][cur[1]] == "V":
            while came_from[cur] != start:
                cur = came_from[cur]
            return cur
        for nxt in neighbors(grid, cur):
            if nxt in came_from:
                continue
            if avoid_fire and grid[nxt[0]][nxt[1]] == "F":
                continue
            came_from[nxt] = cur
            queue.append(nxt)
    return None


def astar(grid, start, goal):
    """A* search. Returns (next cell, total cost) of the cheapest path, or None."""

    def heuristic(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    heap = [(heuristic(start), 0, start)]
    came_from = {start: None}
    best_cost = {start: 0}
    while heap:
        _, cost, cur = heapq.heappop(heap)
        if cur == goal:
            total = cost
            while came_from[cur] != start:
                cur = came_from[cur]
            return cur, total
        if cost > best_cost[cur]:
            continue
        for nxt in neighbors(grid, cur):
            step = FIRE_COST if grid[nxt[0]][nxt[1]] == "F" else 1
            new_cost = cost + step
            if new_cost < best_cost.get(nxt, 10 ** 9):
                best_cost[nxt] = new_cost
                came_from[nxt] = cur
                heapq.heappush(heap, (new_cost + heuristic(nxt), new_cost, nxt))
    return None


# -------------------------------------------------------------------- agents
class Agent:
    name = "Agent"

    def __init__(self, base_grid, start, schedule, seed=0):
        self.grid = [row[:] for row in base_grid]  # this agent's own copy of the world
        self.pos = start
        self.schedule = schedule
        self.rng = random.Random(seed)
        self.score = 0
        self.rescued = 0
        self.steps = 0
        self.done = False

    def choose_move(self):
        raise NotImplementedError

    def step(self):
        if self.done:
            return
        self.pos = self.choose_move()
        self.steps += 1
        self.score -= 1  # every step costs one point
        r, c = self.pos
        if self.grid[r][c] == "V":
            self.rescued += 1
            self.score += 10
            self.grid[r][c] = "."
        elif self.grid[r][c] == "F":
            self.score -= 5
        # the world changes: fire spreads (same schedule for every agent)
        if self.steps in self.schedule:
            fr, fc = self.schedule[self.steps]
            self.grid[fr][fc] = "F"
            if (fr, fc) == self.pos:
                self.score -= 5
        if count_victims(self.grid) == 0 or self.steps >= MAX_STEPS:
            self.done = True


class RandomAgent(Agent):
    name = "Random"

    def choose_move(self):
        return self.rng.choice(list(neighbors(self.grid, self.pos)))


class ReflexAgent(Agent):
    """Simple reflex: sees only its 4 neighbouring cells, no memory."""
    name = "Reflex"

    def choose_move(self):
        options = list(neighbors(self.grid, self.pos))
        for cell in options:                       # rule 1: victim next to me
            if self.grid[cell[0]][cell[1]] == "V":
                return cell
        safe = [c for c in options if self.grid[c[0]][c[1]] != "F"]
        return self.rng.choice(safe if safe else options)   # rule 2: avoid fire


class ModelBasedAgent(Agent):
    """Model-based reflex: like Reflex, but remembers the cells it has visited."""
    name = "Model-based"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.visited = {self.pos: 1}

    def choose_move(self):
        options = list(neighbors(self.grid, self.pos))
        for cell in options:
            if self.grid[cell[0]][cell[1]] == "V":
                return cell
        safe = [c for c in options if self.grid[c[0]][c[1]] != "F"] or options
        least = min(self.visited.get(c, 0) for c in safe)
        best = [c for c in safe if self.visited.get(c, 0) == least]
        move = self.rng.choice(best)
        self.visited[move] = self.visited.get(move, 0) + 1
        return move


class GoalAgent(Agent):
    name = "Goal-based"

    def choose_move(self):
        move = first_step_to_nearest_victim(self.grid, self.pos, avoid_fire=True)
        if move is None:
            move = first_step_to_nearest_victim(self.grid, self.pos, avoid_fire=False)
        return move if move is not None else self.pos


class AStarAgent(Agent):
    """Search-based: picks the cheapest path to a victim, counting fire cost. Re-plans every step."""
    name = "A*"

    def choose_move(self):
        victims = [(r, c) for r, row in enumerate(self.grid)
                   for c, ch in enumerate(row) if ch == "V"]
        best = None
        for victim in victims:
            result = astar(self.grid, self.pos, victim)
            if result is not None and (best is None or result[1] < best[1]):
                best = result
        return best[0] if best is not None else self.pos


class CustomAgent(Agent):
    """Wraps choose_move(grid, pos) from custom_agent.py so anyone can add their own agent."""
    name = "Custom"

    def __init__(self, *args, func=None, label="Custom", **kwargs):
        super().__init__(*args, **kwargs)
        self.func = func
        self.name = label

    def choose_move(self):
        try:
            move = self.func([row[:] for row in self.grid], self.pos)
        except Exception:
            return self.pos
        if move in set(neighbors(self.grid, self.pos)):
            return move
        return self.pos


def load_custom_agent(folder="."):
    """Returns (function, label) from custom_agent.py if it exists, else None."""
    path = os.path.join(folder, "custom_agent.py")
    if not os.path.exists(path):
        return None
    try:
        spec = importlib.util.spec_from_file_location("custom_agent", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.choose_move, getattr(module, "NAME", "Custom")
    except Exception as err:
        print("Could not load custom_agent.py:", err)
        return None


BUILTIN = [RandomAgent, ReflexAgent, ModelBasedAgent, GoalAgent, AStarAgent]


def make_agents(base_grid, start, seed, custom=None):
    schedule = make_fire_schedule(base_grid, start, seed)
    agents = [cls(base_grid, start, schedule, seed=seed * 10 + i) for i, cls in enumerate(BUILTIN)]
    if custom is not None:
        func, label = custom
        agents.append(CustomAgent(base_grid, start, schedule, seed=seed, func=func, label=label))
    return agents