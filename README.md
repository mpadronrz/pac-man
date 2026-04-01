# Pac-Man 👻

**A fully playable Pac-Man clone built from scratch with Python, Pygame, and a clean MVC architecture.**

![Pac-Man Gameplay](assets/demo.gif)

---

## Overview

A complete implementation of the arcade classic, featuring procedurally generated mazes, four ghosts with distinct AI personalities, a power-up system, persistent highscores, and a full game loop with title screen, pause menu, and end-of-game flow. Every level is unique — mazes are generated at runtime using a seed-based algorithm, ensuring replayability while keeping layouts deterministic.

The project was built with architectural rigor as a first-class goal. Before writing a single line of game logic, we spent two days designing the full MVC structure — defining every model, controller, and renderer, mapping their interfaces, and assigning ownership. The result is a codebase where responsibilities are sharply separated: models know nothing about Pygame surfaces, views know nothing about game rules, and controllers orchestrate everything without doing either.

```
Pac-Man eats pellets → Model updates score → Controller checks win condition → View redraws HUD
Ghost touches Pac-Man → Controller checks power-up state → Model loses life or ghost dies → View reflects result
```

---

## Architecture

The entire application follows a strict **Model-View-Controller** pattern. This wasn't retrofitted — it was the foundation. The diagram below maps every class in the project to its MVC role and shows the data flow between layers.

<!-- TODO: Replace with your actual rendered SVG or link to the raw file -->
![MVC Architecture Diagram](assets/MVC.svg)

### Models — State and Logic

Models own all game state and business rules. They have zero knowledge of rendering or input handling.

| Class | Responsibility |
|:---|:---|
| `PacMan` | Position, direction, buffered input (anticipatory turning), movement physics, cell snapping |
| `Maze` | Stores the bitmask matrix, manages the pellet grid, validates traversability per direction |
| `Ghost` (abstract) | Base movement, direction selection via shortest-distance heuristic, vulnerable state, spawn memory |
| `Blinky` | Targets Pac-Man's exact tile — pure pursuit |
| `Pynky` | Targets 4 tiles ahead of Pac-Man's facing direction — ambush behavior |
| `Inky` | Picks random offset targets — chaotic, unpredictable movement |
| `Clyde` | Chases until within radius, then retreats to corner — shy behavior |
| `GameStats` | Lives, score, level counter, point values per pellet/ghost type |
| `SettingsParser` | Pydantic-validated config loader with automatic fallback to defaults |
| `HighscoresValidator` | Persistent top-10 leaderboard with sorted insertion and file I/O |
| `Direction` | Enum with vector, bitmask, angle, and opposite-direction support |

### Controllers — Orchestration and State Machines

Controllers process input, update models, and tell views what to draw. They never touch pixels directly.

| Class | Responsibility |
|:---|:---|
| `MainController` | Master loop and screen state machine (`TITLE → GAME → END → TITLE`) |
| `GameController` | Per-frame game tick: move entities, check collisions, eat pellets, manage power-up timer, handle pause |
| `TitleController` | Menu navigation across main menu, highscores view, and instructions view |
| `EndController` | Win/lose display, highscore name entry (3-char input), score persistence |
| `ScreenController` | Abstract base — defines the `run(dt, events) → Optional[ScreenType]` contract |

### Views — Pure Rendering

Views receive data and draw it. They hold no game state and make no decisions.

| Class | Responsibility |
|:---|:---|
| `GameRenderer` | Draws the maze (bitmask walls), pellets, Pac-Man (animated mouth), ghosts, HUD, and pause overlay |
| `TitleRenderer` | Renders main menu options, highscore table with aligned columns, and instructions screen |
| `EndRenderer` | Draws win/lose screens, score display, and the highscore name input interface |
| `SpriteManager` | Loads all PNG assets at startup into a dictionary keyed by `AssetType`, handles scaling and rotation |

---

## Ghost AI

Each ghost extends the abstract `Ghost` base class and implements a single method — `get_target_cell` — that defines its personality. The base class handles all shared logic: grid movement, direction selection via shortest-distance heuristic, vulnerable state retreat, and sprite animation.

```
        Blinky (Red)              Pynky (Pink)              Inky (Blue)              Clyde (Orange)
    ┌────────────────┐       ┌────────────────┐       ┌────────────────┐       ┌────────────────┐
    │  Direct chase   │       │  4 tiles ahead  │       │ Random offset   │       │ Chase or flee   │
    │  Target = Pac   │       │  of Pac-Man's   │       │ from current    │       │ based on        │
    │  Man's tile     │       │  facing dir     │       │ position        │       │ distance        │
    └────────────────┘       └────────────────┘       └────────────────┘       └────────────────┘
```

When Pac-Man eats a super pellet, all ghosts enter **vulnerable mode** — they reverse course and flee toward their spawn corners. Eating a vulnerable ghost awards bonus points and respawns it.

---

## Procedural Maze Generation

Mazes are not hardcoded. Each level is generated at runtime by the `mazegenerator` library using a configurable seed and grid dimensions. The generator produces a 2D bitmask matrix where each cell encodes its open walls as a 4-bit integer (N=1, E=2, S=4, W=8). A value of `15` means all walls closed — a solid block.

Pellets are placed on every traversable cell. The four corner cells receive **super pellets** that activate the ghost vulnerability power-up.

---

## Project Structure

```
.
├── assets/                          # Sprites, architecture diagram, demo GIF
│   ├── MVC.svg
│   ├── pacman_opened.png
│   ├── pacman_closed.png
│   ├── blinky_left.png / blinky_right.png
│   ├── pinky_left.png  / pinky_right.png
│   ├── inky_left.png   / inky_right.png
│   ├── clyde_left.png  / clyde_right.png
│   └── frightened_ghost.png
├── src/
│   ├── __main__.py                  # Entry point
│   ├── constants.py                 # Cell size, speeds, thresholds
│   ├── controllers/
│   │   ├── screen_controller.py     # Abstract base (ScreenController)
│   │   ├── main_controller.py       # Master loop & state machine
│   │   ├── game_controller.py       # In-game tick, collisions, pause
│   │   ├── title_controller.py      # Menu navigation
│   │   └── end_controller.py        # Game over & highscore entry
│   ├── models/
│   │   ├── pacman_model.py          # Pac-Man entity
│   │   ├── maze_model.py            # Maze grid & pellets
│   │   ├── game_stats.py            # Score, lives, level tracking
│   │   ├── directions.py            # Direction enum with vectors & bitmasks
│   │   ├── states.py                # PelletEffect, EndViewState, AssetType
│   │   ├── ghosts/
│   │   │   ├── base.py              # Abstract Ghost with shared movement
│   │   │   ├── blinky.py            # Red — direct pursuit
│   │   │   ├── pynky.py             # Pink — ambush
│   │   │   ├── inky.py              # Blue — random
│   │   │   └── clyde.py             # Orange — shy
│   │   └── parser/
│   │       ├── settings_parser.py   # Pydantic config loader
│   │       └── highscores_validator.py  # Persistent leaderboard
│   └── views/
│       ├── sprite_manager.py        # Asset loading & caching
│       ├── game_renderer.py         # Maze, entities, HUD drawing
│       ├── title_renderer.py        # Menu & highscore rendering
│       └── end_renderer.py          # Win/lose/name-entry screens
├── tests/
│   ├── unit/
│   │   ├── controllers/
│   │   │   └── test_game_controller.py
│   │   └── models/
│   │       ├── test_maze_model.py
│   │       └── test_pacman_model.py
│   └── integration/
│       └── test_pacman_maze_collision.py
├── default_files/                   # Fallback config & highscores
├── config.json                      # Game settings
├── highscores.json                  # Persistent top-10 leaderboard
├── libs/                            # Bundled maze generator wheel
├── Makefile
└── pyproject.toml
```

---

## Configuration

All game parameters are externalized in `config.json` and validated at startup with Pydantic. If the file is missing or malformed, the game falls back to `default_files/default_config.json` automatically.

```json
{
    "highscore_filename": "highscores.json",
    "levels_quantity": 3,
    "width": 14,
    "height": 12,
    "lives": 3,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90
}
```

| Field | Description | Constraints |
|:---|:---|:---|
| `width` / `height` | Maze grid dimensions | 10–40 |
| `lives` | Starting lives | ≥ 1 |
| `levels_quantity` | Number of levels to beat | ≥ 1 |
| `seed` | Maze generation seed | ≥ 0 |
| `level_max_time` | Seconds per level | ≥ 1 |

---

## Installation & Usage

**Requirements:** Python 3.12+, [`uv`](https://github.com/astral-sh/uv)

```bash
# Install dependencies
make install
# or
uv sync
```

**Run the game:**
```bash
make run
# or
uv run python -m src
```

**Other targets:**
```bash
make test          # Run unit & integration tests
make lint          # flake8 + mypy
make lint-strict   # mypy --strict
make debug         # Launch with pdb
make clean         # Remove caches and venv
```

---

## Controls

| Key | Action |
|:---|:---|
| `↑` `↓` `←` `→` | Move Pac-Man (input is buffered — press before reaching an intersection) |
| `Esc` | Pause / Resume |
| `Enter` | Confirm menu selection |
| `Backspace` | Go back in menus |

---

## Technical Stack

| Component | Technology |
|:---|:---|
| Language | Python 3.12+ |
| Game framework | Pygame |
| Data validation | Pydantic |
| Maze generation | `mazegenerator` (bundled wheel) |
| Testing | Pytest |
| Linting | flake8 + mypy |
| Package manager | uv |

---

## Authors

| | Role | Focus |
|:---|:---|:---|
| [**@mpadronrz**](https://github.com/mpadronrz) | Engine & Gameplay | `PacMan`, `Maze`, `GameController`, `GameRenderer` — movement physics, collision system, input buffering, maze rendering |
| [**@Edugs94**](https://github.com/Edugs94) | AI & Metagame | `Ghost` hierarchy, `GameStats`, parsers, `MainController`, `ScreenController`, `TitleController`, `EndController`, `SpriteManager`, menu renderers |

The MVC architecture was designed collaboratively before any implementation began.
