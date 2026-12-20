x# Rescue Arena

A 2D Pygame project where four different kinds of AI agents (Random, Reflex, Goal-based and A* search) each try to rescue victims on the same disaster map. A live scoreboard compares how well each strategy performs.

## How it works

Every agent gets its own copy of the same map, so the comparison is fair. All agents move one cell at a time.

| Agent | Type | Strategy |
| ----- | ---- | -------- |
| Random | Baseline | Moves to a random neighbouring cell |
| Reflex | Simple reflex | Sees only its 4 neighbouring cells. Goes to a victim if one is next to it, otherwise moves to a random cell that is not fire |
| Goal-based | Goal-based | Picks the nearest victim with breadth-first search and avoids fire when a safe path exists |
| A* | Search-based | Uses A* search to find the cheapest path to a victim, counting the cost of fire |

## Scoring

- Every step costs 1 point
- Rescuing a victim gives +10 points
- Stepping on fire costs an extra 5 points
- An agent finishes when all its victims are rescued or after 300 steps

## Map legend

The maps are plain text files in the `maps` folder.

| Symbol | Meaning |
| ------ | ------- |
| `#` | Wall |
| `.` | Empty path |
| `A` | Start cell for all agents |
| `V` | Victim to rescue |
| `F` | Fire (hazard) |

You can make your own map by copying `maps/map1.txt`. Keep it surrounded by `#` walls and include exactly one `A`.

## How to run

You need Python 3 installed.

    git clone https://github.com/fuliqbutt246/AI-F26-Project-199-246.git
    cd AI-F26-Project-199-246
    pip install -r requirements.txt
    python main.py

A window opens with four maps side by side and a scoreboard at the bottom. Close the window to quit.

To use another map: `python main.py maps/map2.txt`

Note: this project uses `pygame-ce` (a maintained version of Pygame that also installs on newer Python versions). The code still uses `import pygame`.

## Project files

- `main.py` - the game, the agents and the scoreboard
- `maps/map1.txt` and `maps/map2.txt` - the maps
- `requirements.txt` - Python dependencies
- `PROPOSAL.md` - the project proposal

## Team

- Falaq Butt
- Ahmad Raza