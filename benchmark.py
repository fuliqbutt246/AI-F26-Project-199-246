"""Run every agent many times on every map, save results/results.csv, summary.csv and chart.png.

Run:  python benchmark.py [number of trials, default 20]
"""
import csv
import glob
import os
import sys

import pygame

from arena import find_start, load_custom_agent, load_map, make_agents


def run_trial(base_grid, start, seed, custom):
    agents = make_agents(base_grid, start, seed, custom)
    while not all(a.done for a in agents):
        for a in agents:
            a.step()
    return agents


def draw_chart(summary, agent_names, path):
    maps = sorted({row["map"] for row in summary})
    colors = [(30, 100, 220), (230, 190, 40), (230, 90, 160), (150, 60, 200), (40, 190, 170), (120, 120, 120)]
    pygame.font.init()
    font = pygame.font.SysFont(None, 22)
    big = pygame.font.SysFont(None, 30)
    width, height = 900, 520
    left, bottom, top = 70, 90, 70
    surf = pygame.Surface((width, height))
    surf.fill((255, 255, 255))
    surf.blit(big.render("Average score per agent (higher is better)", True, (20, 20, 20)), (left, 20))
    values = [row["avg_score"] for row in summary]
    lo, hi = min(0, min(values)), max(values) * 1.1 + 1
    plot_h = height - top - bottom
    plot_w = width - left - 30

    def y_of(v):
        return top + plot_h - (v - lo) / (hi - lo) * plot_h

    pygame.draw.line(surf, (120, 120, 120), (left, y_of(0)), (left + plot_w, y_of(0)), 2)
    span = hi - lo
    tick_step = next(t for t in (10, 20, 50, 100, 200, 500) if span / t <= 10)
    for tick in range(int(lo // tick_step) * tick_step, int(hi) + 1, tick_step):
        pygame.draw.line(surf, (225, 225, 225), (left, y_of(tick)), (left + plot_w, y_of(tick)), 1)
        surf.blit(font.render(str(tick), True, (90, 90, 90)), (left - 45, y_of(tick) - 8))
    group_w = plot_w / len(maps)
    bar_w = group_w * 0.8 / len(agent_names)
    for mi, m in enumerate(maps):
        gx = left + mi * group_w + group_w * 0.1
        for ai, name in enumerate(agent_names):
            row = next((r for r in summary if r["map"] == m and r["agent"] == name), None)
            if row is None:
                continue
            v = row["avg_score"]
            x = gx + ai * bar_w
            rect = pygame.Rect(int(x), int(min(y_of(v), y_of(0))), int(bar_w - 3), int(abs(y_of(v) - y_of(0))))
            pygame.draw.rect(surf, colors[ai % len(colors)], rect)
            surf.blit(font.render(f"{v:.0f}", True, (20, 20, 20)), (int(x), int(y_of(max(v, 0))) - 16))
        label = font.render(m, True, (20, 20, 20))
        surf.blit(label, (gx + group_w * 0.4 - label.get_width() / 2, height - bottom + 10))
    lx = left
    for ai, name in enumerate(agent_names):
        pygame.draw.rect(surf, colors[ai % len(colors)], pygame.Rect(lx, height - 35, 16, 16))
        txt = font.render(name, True, (20, 20, 20))
        surf.blit(txt, (lx + 22, height - 35))
        lx += 22 + txt.get_width() + 25
    pygame.image.save(surf, path)


def main():
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    os.makedirs("results", exist_ok=True)
    custom = load_custom_agent(".")
    maps = sorted(glob.glob("maps/*.txt"))
    rows = []
    agent_names = []
    for path in maps:
        base_grid = load_map(path)
        start = find_start(base_grid)
        map_name = os.path.splitext(os.path.basename(path))[0]
        for seed in range(1, trials + 1):
            for a in run_trial(base_grid, start, seed, custom):
                if a.name not in agent_names:
                    agent_names.append(a.name)
                rows.append({"map": map_name, "agent": a.name, "trial": seed,
                             "rescued": a.rescued, "steps": a.steps, "score": a.score})
        print("finished", map_name)

    with open("results/results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["map", "agent", "trial", "rescued", "steps", "score"])
        w.writeheader()
        w.writerows(rows)

    summary = []
    for m in sorted({r["map"] for r in rows}):
        for name in agent_names:
            sel = [r for r in rows if r["map"] == m and r["agent"] == name]
            n = len(sel)
            summary.append({"map": m, "agent": name,
                            "avg_rescued": round(sum(r["rescued"] for r in sel) / n, 2),
                            "avg_steps": round(sum(r["steps"] for r in sel) / n, 1),
                            "avg_score": round(sum(r["score"] for r in sel) / n, 1)})
    with open("results/summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["map", "agent", "avg_rescued", "avg_steps", "avg_score"])
        w.writeheader()
        w.writerows(summary)

    draw_chart(summary, agent_names, "results/chart.png")
    print()
    print(f"{'map':8} {'agent':12} {'rescued':>8} {'steps':>7} {'score':>8}")
    for r in summary:
        print(f"{r['map']:8} {r['agent']:12} {r['avg_rescued']:>8} {r['avg_steps']:>7} {r['avg_score']:>8}")
    print("\nSaved: results/results.csv, results/summary.csv, results/chart.png")


if __name__ == "__main__":
    main()