# Rescue Arena (Pygame)

## Team

| Name        | Roll Number    | GitHub                          |
| ----------- | -------------- | ------------------------------- |
| Ahmad Raza  | 24014119-199   | https://github.com/ar7446172        |
| Falaq Butt  | 24014119-246   | https://github.com/fuliqbutt246 |

## Idea

**One sentence:** Rescue Arena is a 2D Pygame game where four different kinds of agents (a simple reflex agent, a goal-based agent, an A* search agent and a random baseline) compete on the same disaster map to rescue as many people as possible, while a scoreboard compares their strategies.

**Who uses it and why:** Students learning AI, and their instructors, who find it hard to see how different agent types actually behave from definitions alone. In Rescue Arena they can watch every agent face exactly the same map and compare scores, steps taken and the choices each one made, so the difference between reflex, goal-based and search-based thinking becomes easy to see.

## Agent Design

**What it perceives (input):** Each agent sees the game world around it: the cells next to it, walls, hazards (fire cells that cost points) and the positions of victims. The reflex agent sees only its neighbouring cells, while the goal-based and A* agents can see the whole grid. The map itself is loaded from a small text file, so every agent faces the same layout.

**How it decides:** Each agent type uses a different strategy:
- Reflex agent: simple if-then rules (if a victim is next to me, rescue it; if a hazard is ahead, turn; otherwise keep moving).
- Goal-based agent: always picks the nearest victim as its goal and moves towards it.
- A* search agent: plans the shortest safe path to a victim, avoiding walls and hazards, and re-plans when the map changes.
- Random baseline: moves randomly, so the other agents have something to be compared with.

**What it does (output / action):** Agents move one cell per turn, rescue victims, lose points on hazards, and the game updates each agent's score. At the end a scoreboard shows rescued victims, steps taken and total score for every agent, and the results are saved to a CSV file.

### Diagram

```mermaid
flowchart TD
    A["Start game: load map and place 4 agents"] --> B["Perceive: each agent reads the world around it"]
    B --> C{"Which agent type?"}
    C -- "Reflex" --> D["Decide: apply simple if-then rules"]
    C -- "Goal-based" --> E["Decide: pick nearest victim as goal"]
    C -- "A-star search" --> F["Decide: plan shortest safe path"]
    C -- "Random" --> G["Decide: choose a random move"]
    D --> H["Act: move, rescue victim, update score"]
    E --> H
    F --> H
    G --> H
    H --> I{"All victims rescued or time up?"}
    I -- "No" --> B
    I -- "Yes" --> J["Show scoreboard and save results to CSV"]
```


   

## Tools and Libraries

| Need              | What we will use                                   |
| ----------------- | -------------------------------------------------- |
| Getting data      | Map loaded from a text file in Python              |
| Processing        | NumPy and Pandas for the grid and scores           |
| Decision making   | Rules, nearest-goal search and A* search           |
| Output            | Pygame window with a live scoreboard and a CSV file |

**How to run it:** After cloning the repository, run `pip install -r requirements.txt` and then `python main.py`.

## Constraints Check

- [x] Runs from a Python script on a local computer
- [x] Does not use n8n, Zapier, GitHub Actions or a hosting service
- [x] Setup steps will be in the README and `requirements.txt` is included
- [x] No API keys are committed (`.env` is in `.gitignore`, `.env.example` is included)
- [x] Can be shown working in about five minutes

## Plan

| Milestone | Goal                                                              | Owner    |
| --------- | ----------------------------------------------------------------- | -------- |
| 1         | Pygame grid with map loading and one agent moving                 | Falaq    |
| 2         | Reflex, goal-based and random agents with scoring                 | Ahmad    |
| 3         | A* search agent, hazards and the scoreboard with CSV output       | Falaq    |
| 4         | README, testing on a fresh clone, demo practice                   | Everyone |

## Risks

| What could go wrong                          | What we will do about it                                    |
| -------------------------------------------- | ----------------------------------------------------------- |
| We run out of time                           | Build a small 10x10 map first and cut extra features first  |
| A* agent is harder than expected             | Keep the other three agents working and add A* last         |
| Pygame fails to install on someone's computer | Test on a fresh clone early and document the exact steps    |