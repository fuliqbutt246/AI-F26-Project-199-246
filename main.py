"""Rescue Arena - live Pygame view.

Run:   python main.py [map file]
Keys:  SPACE pause | R restart with new fire | UP/DOWN speed | ESC quit
"""
import random
import sys

import pygame

from arena import find_start, load_custom_agent, load_map, make_agents

COLORS = {
    "#": (60, 60, 60),     # wall
    ".": (230, 230, 230),  # empty path
    "V": (60, 200, 90),    # victim
    "F": (240, 90, 40),    # fire
}
AGENT_COLORS = [(30, 100, 220), (230, 190, 40), (230, 90, 160),
                (150, 60, 200), (40, 190, 170), (120, 120, 120)]
TITLE_H = 24
ROW_H = 24
GAP = 10
MAX_W, MAX_H = 1250, 680


def layout(n_agents, map_w_cells, map_h_cells):
    cols = 3 if n_agents > 3 else n_agents
    rows = -(-n_agents // cols)
    board_h = ROW_H * n_agents + 10
    cell_w = (MAX_W - (cols - 1) * GAP) // (cols * map_w_cells)
    cell_h = (MAX_H - board_h - rows * TITLE_H - 10) // (rows * map_h_cells)
    cell = max(10, min(40, cell_w, cell_h))
    return cols, rows, cell, board_h


def draw_world(screen, font, agent, color, x0, y0, cell, leader):
    label = agent.name + ("  *" if leader else "")
    screen.blit(font.render(label, True, color), (x0 + 4, y0 + 3))
    top = y0 + TITLE_H
    for r, row in enumerate(agent.grid):
        for c, ch in enumerate(row):
            rect = pygame.Rect(x0 + c * cell, top + r * cell, cell, cell)
            pygame.draw.rect(screen, COLORS.get(ch, (230, 230, 230)), rect)
            pygame.draw.rect(screen, (150, 150, 150), rect, 1)
    for tr, tc in agent.trail[-12:]:
        pygame.draw.circle(screen, color, (x0 + tc * cell + cell // 2, top + tr * cell + cell // 2), max(2, cell // 8))
    r, c = agent.pos
    pygame.draw.circle(screen, color, (x0 + c * cell + cell // 2, top + r * cell + cell // 2), cell // 3)
    if agent.done:
        pygame.draw.rect(screen, color, pygame.Rect(x0, top, len(agent.grid[0]) * cell, len(agent.grid) * cell), 3)


def new_round(base_grid, start, custom, seed):
    agents = make_agents(base_grid, start, seed, custom)
    for a in agents:
        a.trail = [a.pos]
    return agents


def main():
    map_path = sys.argv[1] if len(sys.argv) > 1 else "maps/map1.txt"
    base_grid = load_map(map_path)
    start = find_start(base_grid)
    custom = load_custom_agent(".")
    seed = random.randint(1, 9999)
    agents = new_round(base_grid, start, custom, seed)

    pygame.init()
    mh, mw = len(base_grid), len(base_grid[0])
    cols, rows, cell, board_h = layout(len(agents), mw, mh)
    map_w, map_h = mw * cell, mh * cell
    width = cols * map_w + (cols - 1) * GAP
    height = rows * (map_h + TITLE_H) + board_h + 34
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Rescue Arena  -  " + map_path)
    font = pygame.font.SysFont(None, 24)
    clock = pygame.time.Clock()

    delay = 150
    paused = False
    last = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    seed = random.randint(1, 9999)
                    agents = new_round(base_grid, start, custom, seed)
                elif event.key == pygame.K_UP:
                    delay = max(20, delay - 30)
                elif event.key == pygame.K_DOWN:
                    delay = min(600, delay + 30)

        now = pygame.time.get_ticks()
        if not paused and now - last >= delay:
            for a in agents:
                if not a.done:
                    a.step()
                    a.trail.append(a.pos)
            last = now

        best = max(a.score for a in agents)
        all_done = all(a.done for a in agents)
        screen.fill((20, 20, 20))
        for i, a in enumerate(agents):
            x0 = (i % cols) * (map_w + GAP)
            y0 = (i // cols) * (map_h + TITLE_H)
            draw_world(screen, font, a, AGENT_COLORS[i % len(AGENT_COLORS)], x0, y0, cell,
                       all_done and a.score == best)
        top = rows * (map_h + TITLE_H)
        pygame.draw.rect(screen, (30, 30, 30), pygame.Rect(0, top, width, board_h))
        for i, a in enumerate(agents):
            text = f"{a.name}: rescued {a.rescued} | steps {a.steps} | score {a.score}"
            if a.done:
                text += " | DONE"
            screen.blit(font.render(text, True, AGENT_COLORS[i % len(AGENT_COLORS)]), (10, top + 6 + i * ROW_H))
        info = f"seed {seed} | SPACE pause | R restart | UP/DOWN speed" + ("  | WINNER marked *" if all_done else "")
        screen.blit(font.render(info, True, (200, 200, 200)), (10, height - 22))
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()