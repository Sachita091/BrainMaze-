# 🧠 Brain Maze – Escape the Negative Thoughts

> **VTU AIML Mini-Project | Python + Pygame + BFS Pathfinding AI**

A 2D maze game where the player is trapped inside a mind filled with negative thoughts.
Collect positive emotion tokens, avoid AI-powered monster enemies, and reach the exit portal!

---

## 🎮 How to Play

| Action | Key |
|---|---|
| Move Up | ↑ Arrow |
| Move Down | ↓ Arrow |
| Move Left | ← Arrow |
| Move Right | → Arrow |
| Restart (after game over) | R |
| Quit | ESC |

---

## ✨ Features

- 🗺️ Hand-crafted 21×17 maze
- 🧠 BFS AI pathfinding — enemies intelligently chase the player
- ⭐ 8 collectible positive emotion tokens
- 👾 3 enemy types: Stress, Anxiety, Fear Monster
- 🌀 Animated exit portal
- 💥 Particle effects on token collection
- 🕑 Live score + timer HUD
- 📱 Start, Game Over, and Win screens
- 🎨 All graphics drawn with Pygame (no external images needed)

---

## 🗂️ Project Structure

```
BrainMaze/
├── main.py           ← Game loop, screens, drawing
├── player.py         ← Player movement and rendering
├── enemy.py          ← Enemy AI, BFS-powered chasing
├── maze.py           ← Maze layout, wall/floor drawing
├── pathfinding.py    ← BFS algorithm (the AI brain)
├── assets/           ← Placeholder folder (graphics built in code)
├── requirements.txt  ← Python dependencies
└── README.md         ← This file
```

---

## 🚀 Setup & Installation

### Step 1 — Install Python

1. Go to [python.org/downloads](https://python.org/downloads)
2. Download **Python 3.10** or higher
3. During install, tick ✅ **"Add Python to PATH"**
4. Click **Install Now**

Verify: open a terminal and type `python --version`

---

### Step 2 — Install VS Code

1. Go to [code.visualstudio.com](https://code.visualstudio.com)
2. Download and install
3. Install the **Python extension** from the VS Code extensions panel

---

### Step 3 — Open the Project in VS Code

1. Unzip / copy the `BrainMaze` folder to your Desktop
2. Open VS Code → **File → Open Folder** → select `BrainMaze`
3. Open the terminal: **Ctrl + `**

---

### Step 4 — Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

You will see `(venv)` in your terminal prompt.

---

### Step 5 — Install Pygame

```bash
pip install -r requirements.txt
```

---

### Step 6 — Run the Game

```bash
python main.py
```

The game window will open immediately!

---

## 📤 Upload to GitHub

### Step 1 — Create a GitHub account at [github.com](https://github.com)

### Step 2 — Create a new repository
- Name: `brain-maze`
- Visibility: Public
- Do NOT add README (you already have one)

### Step 3 — Run these commands in your terminal

```bash
git init
git add .
git commit -m "Initial commit: Brain Maze AIML Project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/brain-maze.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your actual GitHub username.

---

## 📘 Project Report

### 1. Project Objective

Brain Maze is a 2D maze game designed to demonstrate the application of Artificial Intelligence (specifically graph search algorithms) in game development. The project visualises mental wellness concepts — positive emotions as collectibles and negative thoughts as intelligent enemies — making it both educational and interactive.

---

### 2. AI Concept Used

**Breadth-First Search (BFS) Pathfinding**

BFS is an uninformed search algorithm that explores a graph level by level, guaranteeing the shortest path between two nodes in an unweighted graph. In this game, the maze is modelled as an unweighted grid graph where each open cell is a node connected to its walkable neighbours.

---

### 3. BFS Pathfinding Explanation

**Algorithm steps:**

1. Represent the maze as a 2-D grid: `0` = open, `1` = wall
2. Start from the enemy's current cell `(row, col)`
3. Use a **queue** (FIFO) and a **visited** set
4. At each step, dequeue a cell and check its 4 neighbours (up, down, left, right)
5. Skip walls and already-visited cells
6. If a neighbour equals the player's cell → trace back the path and return the **first step**
7. Repeat until the player is found or all reachable cells are exhausted

**Why BFS?**
- Guaranteed shortest path (great for a fair game)
- Easy to understand and explain
- Works perfectly on grid-based mazes
- Time complexity: O(V + E) — very efficient for small mazes

**Code location:** `pathfinding.py` → function `bfs(maze_grid, start, goal)`

---

### 4. System Architecture

```
main.py (Game Controller)
    │
    ├── maze.py        → Stores grid layout, draws walls/floor/portal
    ├── player.py      → Reads keyboard, moves on grid, draws sprite
    ├── enemy.py       → Calls BFS every 25 frames, moves toward player
    └── pathfinding.py → Pure BFS algorithm, returns next step
```

**Data flow:**
```
[Arrow Key Press] → player.py → updates (row, col)
                                       ↓
[Every 25 frames] → pathfinding.bfs(grid, enemy_pos, player_pos)
                  → returns next_cell
                  → enemy moves to next_cell
```

---

### 5. Advantages

- **Smart enemies** — enemies never get stuck; BFS finds a path around any maze layout
- **Educational** — clearly demonstrates a real AI algorithm in action
- **Scalable** — adding more enemies or a larger maze requires no algorithm changes
- **No external libraries** — only Pygame needed, runs on any OS
- **All graphics procedural** — no image files needed

---

### 6. Limitations

- BFS recalculates every 25 frames; in real-time the enemies can seem to "know" the layout perfectly, which reduces challenge
- BFS does not account for other enemies — they may overlap
- No difficulty levels (enemy speed is fixed)
- No persistent high score storage

---

### 7. Future Enhancements

| Enhancement | Description |
|---|---|
| A* Algorithm | Replace BFS with A* for faster calculation on larger mazes |
| Difficulty Levels | Increase enemy speed or add more enemies on higher levels |
| Sound Effects | Add background music and collection sounds with `pygame.mixer` |
| High Score | Save best scores to a local JSON file |
| Power-ups | Add temporary invincibility or freeze tokens |
| Level System | Multiple maze layouts with increasing complexity |
| Multiplayer | Two-player co-op using keyboard sharing |

---

## 👨‍💻 Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Main programming language |
| Pygame 2.5 | 2D game rendering, input, animation |
| BFS (custom) | AI enemy pathfinding |
| `collections.deque` | Efficient queue for BFS |

---

## 📄 Disclaimer

Built as a VTU AIML mini-project for educational purposes.

---

*"Every maze has an exit. So does every difficult thought."* 🧠
