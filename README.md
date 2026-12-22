# Rescue Arena

A 2D Pygame project where different kinds of AI agents try to rescue victims on the same disaster map. Every agent perceives its world, decides how to move, and acts. A live scoreboard compares the strategies, and a benchmark runs them many times and saves the results as CSV files and a chart.

## The agents

| Agent | Type | How it decides |
| ----- | ---- | -------------- |
| Random | Baseline | Moves to a random neighbouring cell |
| Reflex | Simple reflex | Sees only its 4 neighbouring cells. Goes to a victim if one is next to it, otherwise moves to a random cell that is not fire. No memory |
| Model-based | Model-based reflex | Like Reflex, but remembers the cells it has visited and prefers new ones |
| Goal-based | Goal-based | Picks the nearest victim with breadth-first search and avoids fire when a safe path exists |
| A* | Search-based | Uses A* search to find the cheapest path to a victim, counting the cost of fire, and re-plans at every step |
| Custom | Your own | Loaded from `custom_agent.py`. The sample agent (Greedy) walks in a straight line towards the nearest victim and gets stuck behind walls, which shows why planning matters |

## How it works

- Every agent gets its own copy of the same map, so the comparison is fair.
- The world changes: every 8 steps a new fire appears next to an existing fire. The fire pattern is the same for every agent in a round.
- Every step costs 1 point, rescuing a victim gives +10, and standing on fire costs an extra 5.
- An agent finishes when all victims are rescued or after 400 steps.

## How to run

You need Python 3 installed.

    git clone https://github.com/fuliqbutt246/AI-F26-Project-199-246.git
    cd AI-F26-Project-199-246
    pip install -r requirements.txt
    python main.py

To use another map:

    python main.py maps/map2.txt
    python main.py maps/map3.txt

Keys in the window: SPACE pauses, R starts a new round with new fire, UP and DOWN change the speed, ESC quits. The best agent is marked with a star when the round ends.

## Benchmark (results as CSV and chart)

    python benchmark.py

This runs every agent 20 times on every map in the `maps` folder and saves:

- `results/results.csv` - every single run
- `results/summary.csv` - the averages per map and agent
- `results/chart.png` - a bar chart of the average scores

## Add your own agent

Open `custom_agent.py`, change `NAME`, and write your own `choose_move(grid, pos)`. It receives the map and the agent position and must return the next cell (row, column). Your agent then appears in the arena and in the benchmark.

## Map legend

Maps are plain text files in the `maps` folder. Make your own by copying one of them.

| Symbol | Meaning |
| ------ | ------- |
| `#` | Wall |
| `.` | Empty path |
| `A` | Start cell for all agents |
| `V` | Victim to rescue |
| `F` | Fire (hazard) |

Keep the map surrounded by `#` walls, make all lines the same length, and include exactly one `A`.

## Results

In our runs, A* and Goal-based score highest, Model-based comes next because its memory stops it from walking in circles, and Reflex, Random and the sample Greedy agent score lowest, especially on the large map. See `results/summary.csv` for the numbers.

## Project files

- `main.py` - the live Pygame window
- `arena.py` - the game rules and all agents
- `benchmark.py` - runs many rounds and writes the results
- `custom_agent.py` - the place to add your own agent
- `maps/` - the maps
- `results/` - CSV files and chart from the benchmark
- `requirements.txt` - Python dependencies (pygame-ce)
- `PROPOSAL.md` - the project proposal

The project uses `pygame-ce`, a maintained version of Pygame that also installs on newer Python versions. The code still uses `import pygame`.

## Team

- Falaq Butt
- Ahmad Raza