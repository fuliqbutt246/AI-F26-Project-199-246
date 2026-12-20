import sys
import heapq
import random
from collections import deque

import pygame

CELL = 30         # size of one square in pixels
GAP = 10          # space between the maps
TITLE_H = 28      # height of the name bar above each map
ROW_H = 28        # height of one scoreboard row
MAX_STEPS = 300
MOVE_DELAY = 150  # milliseconds between moves
FIRE_COST = 6     # one step (1) plus the fire penalty (5)

COLORS = {
    "#": (60, 60, 60),     # wall
    ".": (230, 230, 230),  # empty path
    "V": (60, 200, 90),    # victim
    "F": (240, 90, 40),    # fire (hazard)
}
AGENT_COLORS = [(30, 100, 220), (230, 190, 40), (150, 60, 200), (40, 190, 170)]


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
        if grid[nr][nc] != "#":
            yield (nr, nc)


def count_victims(grid):
    return sum(row.count("V") for row in grid)


def first_step_to_nearest_victim(grid, start, avoid_fire):
    """Breadth-first search: returns the next cell on the shortest path to a victim."""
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
    """A* search: returns (next cell, total cost) of the cheapest path, or None."""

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


class Agent:
    name = "Agent"

    def __init__(self, base_grid, pos):
        self.grid = [row[:] for row in base_grid]  # this agent's own copy of the map
        self.pos = pos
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
        if count_victims(self.grid) == 0 or self.steps >= MAX_STEPS:
            self.done = True


class RandomAgent(Agent):
    name = "Random"

    def choose_move(self):
        return random.choice(list(neighbors(self.grid, self.pos)))


class ReflexAgent(Agent):
    """Simple reflex agent: looks only at its 4 neighbouring cells, no planning."""
    name = "Reflex"

    def choose_move(self):
        options = list(neighbors(self.grid, self.pos))
        # Rule 1: a victim right next to me -> go there
        for cell in options:
            if self.grid[cell[0]][cell[1]] == "V":
                return cell
        # Rule 2: avoid fire, then move to any safe neighbour
        safe = [cell for cell in options if self.grid[cell[0]][cell[1]] != "F"]
        return random.choice(safe if safe else options)


class GoalAgent(Agent):
    name = "Goal-based"

    def choose_move(self):
        move = first_step_to_nearest_victim(self.grid, self.pos, avoid_fire=True)
        if move is None:  # no safe path, accept the fire
            move = first_step_to_nearest_victim(self.grid, self.pos, avoid_fire=False)
        return move if move is not None else self.pos


class AStarAgent(Agent):
    """Search-based agent: picks the victim with the cheapest path, fire cost included."""
    name = "A*"

    def choose_move(self):
        victims = [
            (r, c)
            for r, row in enumerate(self.grid)
            for c, ch in enumerate(row)
            if ch == "V"
        ]
        best = None
        for victim in victims:
            result = astar(self.grid, self.pos, victim)
            if result is not None and (best is None or result[1] < best[1]):
                best = result
        return best[0] if best is not None else self.pos


def draw_world(screen, font, agent, color, x0):
    title = font.render(agent.name, True, color)
    screen.blit(title, (x0 + 4, 4))
    for r, row in enumerate(agent.grid):
        for c, ch in enumerate(row):
            rect = pygame.Rect(x0 + c * CELL, TITLE_H + r * CELL, CELL, CELL)
            pygame.draw.rect(screen, COLORS.get(ch, (230, 230, 230)), rect)
            pygame.draw.rect(screen, (150, 150, 150), rect, 1)
    r, c = agent.pos
    center = (x0 + c * CELL + CELL // 2, TITLE_H + r * CELL + CELL // 2)
    pygame.draw.circle(screen, color, center, CELL // 3)


def draw_scoreboard(screen, font, agents, top, width):
    panel_h = ROW_H * len(agents) + 10
    pygame.draw.rect(screen, (30, 30, 30), pygame.Rect(0, top, width, panel_h))
    for i, agent in enumerate(agents):
        text = f"{agent.name}: rescued {agent.rescued} | steps {agent.steps} | score {agent.score}"
        if agent.done:
            text += " | DONE"
        label = font.render(text, True, AGENT_COLORS[i % len(AGENT_COLORS)])
        screen.blit(label, (10, top + 8 + i * ROW_H))


def main():
    map_path = sys.argv[1] if len(sys.argv) > 1 else "maps/map1.txt"
    base_grid = load_map(map_path)
    start = find_start(base_grid)
    agents = [
        RandomAgent(base_grid, start),
        ReflexAgent(base_grid, start),
        GoalAgent(base_grid, start),
        AStarAgent(base_grid, start),
    ]

    pygame.init()
    map_w = len(base_grid[0]) * CELL
    map_h = len(base_grid) * CELL
    width = len(agents) * map_w + (len(agents) - 1) * GAP
    panel_h = ROW_H * len(agents) + 10
    screen = pygame.display.set_mode((width, TITLE_H + map_h + panel_h))
    pygame.display.set_caption("Rescue Arena")
    font = pygame.font.SysFont(None, 26)
    clock = pygame.time.Clock()

    last_move = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        now = pygame.time.get_ticks()
        if now - last_move >= MOVE_DELAY:
            for agent in agents:
                agent.step()
            last_move = now

        screen.fill((20, 20, 20))
        for i, agent in enumerate(agents):
            draw_world(screen, font, agent, AGENT_COLORS[i % len(AGENT_COLORS)], i * (map_w + GAP))
        draw_scoreboard(screen, font, agents, TITLE_H + map_h, width)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()