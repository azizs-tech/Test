# Snake.io - Python Game

A 2D arcade snake game built with **Python** and **Pygame**, inspired by the gameplay of Snake.io.

## Features

- Smooth snake movement controlled by the mouse or WASD / arrow keys.
- Collect colorful food orbs to grow longer.
- Hold **SPACE** or the **left mouse button** to boost (boosting gradually costs length).
- AI-controlled snakes compete for food in the arena.
- Snake collision and world-boundary game-over rules.
- Live leaderboard and minimap.
- Press **ENTER** to restart after a game over.

## Requirements

- Python 3.9 or newer
- Pygame

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/azizs-tech/Test.git
   cd Test
   ```

2. (Optional) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Run the Game

```bash
python main.py
```

## Controls

| Action | Control |
|---|---|
| Steer | Move the mouse, or use A/D / Left/Right |
| Boost | Hold SPACE or the left mouse button |
| Restart after game over | ENTER |
| Quit | ESC or close the window |

## Project Structure

- `main.py` - game loop, player and AI snakes, food, collisions, HUD and minimap.
- `requirements.txt` - Python dependencies.

## Disclaimer

This is an independent fan-made project inspired by Snake.io. It is not affiliated with, endorsed by, or connected to the original Snake.io game or its developers.
