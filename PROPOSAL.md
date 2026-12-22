## Idea

**One sentence:** Rescue Arena is a 2D Pygame game where five kinds of AI agents (Random, Reflex, Model-based, Goal-based and A* search), plus an optional user-written agent, compete on the same disaster map to rescue victims while fire spreads, and a scoreboard, CSV files and a chart compare their strategies.

**Who uses it and why:** Students learning AI, and their instructors, who find it hard to see how different agent types behave from definitions alone. In Rescue Arena every agent faces exactly the same map and the same spreading fire, so the difference between reflex, memory-based, goal-based and search-based thinking becomes easy to see and measure.

## Agent Design

**What it perceives (input):** Each agent sees its world: walls, fire cells (which cost points), victims and its own position. The Reflex agent sees only its 4 neighbouring cells, the Model-based agent also remembers where it has been, and the Goal-based and A* agents see the whole map. The map is loaded from a text file, and the world changes because the fire spreads every few steps.

**How it decides:** Each agent type uses a different strategy:
- Random: moves to a random neighbouring cell (baseline).
- Reflex: simple if-then rules (a victim next to me, go there; otherwise avoid fire and move).
- Model-based: like Reflex, but remembers visited cells and prefers new ones.
- Goal-based: picks the nearest victim and finds the shortest path with breadth-first search, avoiding fire.
- A* search: finds the cheapest path to each victim, counting the cost of fire, and re-plans at every step because the fire spreads.

**What it does (output / action):** Agents move one cell per step and rescue victims, and the game updates each score (-1 per step, +10 per rescue, -5 on fire). The live window shows a scoreboard. A separate benchmark runs every agent many times on every map and saves results as CSV files and a bar chart.

### Diagram

```mermaid
flowchart TD
    A["Start: load map and place all agents"] --> B["Perceive: each agent reads the world around it"]
    B --> C{"Which agent type?"}
    C -- "Random" --> D["Decide: choose a random move"]
    C -- "Reflex" --> E["Decide: apply if-then rules on 4 neighbours"]
    C -- "Model-based" --> F["Decide: rules plus memory of visited cells"]
    C -- "Goal-based" --> G["Decide: BFS path to nearest victim"]
    C -- "A-star search" --> H["Decide: cheapest path, fire cost included"]
    D --> I["Act: move, rescue victim, update score"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["World changes: fire may spread"]
    J --> K{"All victims rescued or step limit reached?"}
    K -- "No" --> B
    K -- "Yes" --> L["Show scoreboard and save results to CSV and chart"]
```

## Tools and Libraries

| Need              | What we will use                                              |
| ----------------- | ------------------------------------------------------------- |
| Getting data      | Maps loaded from text files in Python                         |
| Processing        | Python standard library (heapq, collections) for the searches |
| Decision making   | Rules, memory, breadth-first search and A* search             |
| Output            | Pygame window with a live scoreboard, CSV files and a chart   |

**How to run it:** After cloning the repository, run `pip install -r requirements.txt`, then `python main.py` for the live window and `python benchmark.py` for the CSV files and chart.

## Constraints Check

- [x] Runs from a Python script on a local computer
- [x] Does not use n8n, Zapier, GitHub Actions or a hosting service
- [x] Setup steps are in the README and `requirements.txt` is included
- [x] No API keys are used or committed
- [x] Can be shown working in about five minutes

## Plan

| Milestone | Goal                                                              | Owner    |
| --------- | ----------------------------------------------------------------- | -------- |
| 1         | Pygame grid with map loading and one agent moving                 | Falaq    |
| 2         | Reflex, Goal-based and Random agents with scoring                 | Falaq    |
| 3         | A* and Model-based agents, spreading fire, scoreboard             | Falaq    |
| 4         | Second map, choosing a map from the command line                  | Ahmad    |
| 5         | Large map, benchmark with CSV and chart, custom agent option      | Falaq    |
| 6         | README, testing on a fresh clone, demo practice                   | Everyone |

## Risks

| What could go wrong                           | What we will do about it                                       |
| --------------------------------------------- | -------------------------------------------------------------- |
| We run out of time                            | Keep a working version on main and add features on branches    |
| Pygame fails to install on someone's computer | Use pygame-ce, test on a fresh clone and document the steps    |
| Agents with randomness give different results | Use a fixed seed in the benchmark and average over 20 runs     |