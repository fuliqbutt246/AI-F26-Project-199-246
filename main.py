import random
from collections import deque

import pygame

CELL = 50         # size of one square in pixels
ROW_H = 28        # height of one scoreboard row
MAX_STEPS = 300
MOVE_DELAY = 150  # milliseconds between moves

COLORS = {
    "#": (60, 60, 60),     # wall
    ".": (230, 230, 230),  # empty path
    "V": (60, 200, 90),    # victim
    "F": (240, 90, 40),    # fire (hazard)
}
AGENT_COLORS = [(30, 100, 220), (230, 190, 40), (150, 60, 200)]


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


class Agent:
    name = "Agent"

    def __init__(self, pos):
        self.pos = pos
        self.score = 0
        self.rescued = 0
        self.steps = 0

    def choose_move(self, grid):
        raise NotImplementedError

    def step(self, grid):
        self.pos = self.choose_move(grid)
        self.steps += 1
        self.score -= 1  # every step costs one point
        r, c = self.pos
        if grid[r][c] == "V":
            self.rescued += 1
            self.score += 10
            grid[r][c] = "."
        elif grid[r][c] == "F":
            self.score -= 5


class RandomAgent(Agent):
    name = "Random"

    def choose_move(self, grid):
        return random.choice(list(neighbors(grid, self.pos)))


class ReflexAgent(Agent):
    """Simple reflex agent: looks only at its 4 neighbouring cells, no planning."""
    name = "Reflex"

    def choose_move(self, grid):
        options = list(neighbors(grid, self.pos))
        # Rule 1: a victim right next to me -> go there
        for cell in options:
            if grid[cell[0]][cell[1]] == "V":
                return cell
        # Rule 2: avoid fire, then move to any safe neighbour
        safe = [cell for cell in options if grid[cell[0]][cell[1]] != "F"]
        return random.choice(safe if safe else options)


class GoalAgent(Agent):
    name = "Goal-based"

    def choose_move(self, grid):
        move = first_step_to_nearest_victim(grid, self.pos, avoid_fire=True)
        if move is None:  # no safe path, accept the fire
            move = first_step_to_nearest_victim(grid, self.pos, avoid_fire=False)
        return move if move is not None else self.pos


def count_victims(grid):
    return sum(row.count("V") for row in grid)


def draw_map(screen, grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            rect = pygame.Rect(c * CELL, r * CELL, CELL, CELL)
            pygame.draw.rect(screen, COLORS.get(ch, (230, 230, 230)), rect)
            pygame.draw.rect(screen, (150, 150, 150), rect, 1)


def draw_agents(screen, agents):
    n = len(agents)
    for i, agent in enumerate(agents):
        r, c = agent.pos
        offset = int((i - (n - 1) / 2) * 12)
        center = (c * CELL + CELL // 2 + offset, r * CELL + CELL // 2)
        pygame.draw.circle(screen, AGENT_COLORS[i % len(AGENT_COLORS)], center, CELL // 4)


def draw_scoreboard(screen, font, agents, width, map_height, finished):
    panel_h = ROW_H * len(agents) + 10
    pygame.draw.rect(screen, (30, 30, 30), pygame.Rect(0, map_height, width, panel_h))
    for i, agent in enumerate(agents):
        text = f"{agent.name}: rescued {agent.rescued} | steps {agent.steps} | score {agent.score}"
        if finished:
            text += " | DONE"
        label = font.render(text, True, AGENT_COLORS[i % len(AGENT_COLORS)])
        screen.blit(label, (10, map_height + 8 + i * ROW_H))


def main():
    grid = load_map("maps/map1.txt")
    start = find_start(grid)
    agents = [RandomAgent(start), ReflexAgent(start), GoalAgent(start)]

    pygame.init()
    width = len(grid[0]) * CELL
    map_height = len(grid) * CELL
    panel_h = ROW_H * len(agents) + 10
    screen = pygame.display.set_mode((width, map_height + panel_h))
    pygame.display.set_caption("Rescue Arena")
    font = pygame.font.SysFont(None, 26)
    clock = pygame.time.Clock()

    last_move = pygame.time.get_ticks()
    steps = 0
    finished = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        now = pygame.time.get_ticks()
        if not finished and now - last_move >= MOVE_DELAY:
            for agent in agents:
                agent.step(grid)
            steps += 1
            last_move = now
            if count_victims(grid) == 0 or steps >= MAX_STEPS:
                finished = True

        draw_map(screen, grid)
        draw_agents(screen, agents)
        draw_scoreboard(screen, font, agents, width, map_height, finished)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()