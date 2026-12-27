import pygame
import heapq
import random
import time
import json
import os

pygame.init()

# WINDOW
WIDTH, HEIGHT = 1250, 850
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Advanced AI Maze Solver - A* Analytics")
clock = pygame.time.Clock()

# COLORS
BG = (13, 18, 32)
PANEL = (25, 34, 54)
CELL_COLOR = (39, 51, 76)
WHITE = (240, 245, 255)
MUTED = (150, 165, 190)
WALL_COLOR = (70, 83, 108)
GREEN = (35, 210, 135)
RED = (245, 80, 105)
BLUE = (65, 140, 255)
YELLOW = (255, 195, 65)
CYAN = (65, 205, 220)
PURPLE = (165, 115, 245)
BUTTON = (55, 105, 220)

# FONTS
title_font = pygame.font.SysFont("arial", 32, bold=True)
font = pygame.font.SysFont("arial", 19)
small = pygame.font.SysFont("arial", 15)

# GRID
ROWS, COLS = 10, 10
CELL = 55
GX, GY = 35, 150

start = (0, 0)
goal = (9, 9)
walls = set()

# SETTINGS
heuristic_type = "Manhattan"
mode = "wall"
speed = 180

frames = []
frame_index = 0
last_update = 0
searching = False
finished = False

explored = set()
frontier = set()
current_path = []

status = "Ready to search"
path_cost = 0
explored_count = 0
execution_time = 0

comparison = None

# BUTTONS
buttons = {
    "wall": pygame.Rect(670, 150, 245, 42),
    "start_mode": pygame.Rect(935, 150, 245, 42),
    "goal_mode": pygame.Rect(670, 205, 245, 42),
    "random": pygame.Rect(935, 205, 245, 42),
    "heuristic": pygame.Rect(670, 270, 245, 45),
    "search": pygame.Rect(935, 270, 245, 45),
    "compare": pygame.Rect(670, 330, 245, 45),
    "reset": pygame.Rect(935, 330, 245, 45),
    "save": pygame.Rect(670, 390, 245, 42),
    "load": pygame.Rect(935, 390, 245, 42),
    "clear": pygame.Rect(670, 445, 245, 42),
    "slower": pygame.Rect(935, 445, 110, 42),
    "faster": pygame.Rect(1060, 445, 120, 42)
}


def heuristic(a, b, kind):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])

    if kind == "Euclidean":
        return (dx * dx + dy * dy) ** 0.5

    return dx + dy


def solve(kind, animate=False):
    directions = [
        (-1, 0), (1, 0),
        (0, -1), (0, 1)
    ]

    begin = time.perf_counter()

    open_list = []
    counter = 0

    heapq.heappush(
        open_list,
        (heuristic(start, goal, kind), counter, start)
    )

    came_from = {}
    g_score = {start: 0}

    closed = set()
    open_set = {start}
    search_frames = []

    while open_list:
        f, _, current = heapq.heappop(open_list)

        if current in closed:
            continue

        open_set.discard(current)

        if current == goal:
            path = []
            node = goal

            while node in came_from:
                path.append(node)
                node = came_from[node]

            path.append(start)
            path.reverse()

            elapsed = (time.perf_counter() - begin) * 1000

            return path, len(closed), elapsed, search_frames

        closed.add(current)

        if animate:
            search_frames.append((
                set(closed),
                set(open_set),
                [],
                "AI is exploring..."
            ))

        for dr, dc in directions:
            nr = current[0] + dr
            nc = current[1] + dc
            neighbor = (nr, nc)

            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue

            if neighbor in walls or neighbor in closed:
                continue

            new_g = g_score[current] + 1

            if new_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = new_g

                counter += 1
                new_f = new_g + heuristic(
                    neighbor, goal, kind
                )

                heapq.heappush(
                    open_list,
                    (new_f, counter, neighbor)
                )

                open_set.add(neighbor)

    elapsed = (time.perf_counter() - begin) * 1000

    return None, len(closed), elapsed, search_frames


def reset_search():
    global frames, frame_index, searching, finished
    global explored, frontier, current_path
    global path_cost, explored_count, execution_time, status

    frames = []
    frame_index = 0
    searching = False
    finished = False

    explored = set()
    frontier = set()
    current_path = []

    path_cost = 0
    explored_count = 0
    execution_time = 0

    status = "Ready to search"


def start_search():
    global frames, frame_index, searching, finished
    global final_path, path_cost, explored_count
    global execution_time, status

    reset_search()

    path, count, elapsed, search_frames = solve(
        heuristic_type, True
    )

    explored_count = count
    execution_time = elapsed

    if path:
        final_path = path
        path_cost = len(path) - 1

        search_frames.append((
            set(),
            set(),
            list(path),
            "Shortest path found!"
        ))

    else:
        final_path = []
        path_cost = 0

        search_frames.append((
            set(),
            set(),
            [],
            "No path found!"
        ))

    frames = search_frames
    frame_index = 0
    searching = True
    finished = False
    status = "AI is searching..."


final_path = []


def compare_heuristics():
    global comparison, status

    manhattan = solve("Manhattan")
    euclidean = solve("Euclidean")

    comparison = {
        "Manhattan": {
            "nodes": manhattan[1],
            "time": manhattan[2],
            "cost": len(manhattan[0]) - 1 if manhattan[0] else None
        },
        "Euclidean": {
            "nodes": euclidean[1],
            "time": euclidean[2],
            "cost": len(euclidean[0]) - 1 if euclidean[0] else None
        }
    }

    status = "Heuristic comparison completed"


def random_maze():
    global walls, status

    reset_search()
    walls = set()

    for attempt in range(200):
        candidate = set()

        for r in range(ROWS):
            for c in range(COLS):
                pos = (r, c)

                if pos in (start, goal):
                    continue

                if random.random() < 0.25:
                    candidate.add(pos)

        old_walls = walls
        walls = candidate

        path, _, _, _ = solve("Manhattan")

        if path:
            status = "Solvable random maze created"
            return

        walls = old_walls

    walls = set()
    status = "Open maze created - safe fallback"


def save_maze():
    data = {
        "rows": ROWS,
        "cols": COLS,
        "start": list(start),
        "goal": list(goal),
        "walls": [list(w) for w in walls]
    }

    try:
        with open("maze_saved.json", "w") as file:
            json.dump(data, file, indent=4)

        global status
        status = "Maze saved: maze_saved.json"

    except Exception as error:
        status = "Save error: " + str(error)


def load_maze():
    global start, goal, walls, status

    try:
        with open("maze_saved.json", "r") as file:
            data = json.load(file)

        if data["rows"] != ROWS or data["cols"] != COLS:
            status = "Saved maze has different dimensions"
            return

        new_start = tuple(data["start"])
        new_goal = tuple(data["goal"])
        new_walls = {
            tuple(cell) for cell in data["walls"]
        }

        if not (
            0 <= new_start[0] < ROWS
            and 0 <= new_start[1] < COLS
            and 0 <= new_goal[0] < ROWS
            and 0 <= new_goal[1] < COLS
        ):
            status = "Invalid saved maze"
            return

        if new_start in new_walls or new_goal in new_walls:
            status = "Invalid saved maze"
            return

        start = new_start
        goal = new_goal
        walls = new_walls

        reset_search()
        status = "Maze loaded successfully"

    except FileNotFoundError:
        status = "No saved maze found"

    except Exception as error:
        status = "Load error: " + str(error)


def draw_text(text, x, y, color=WHITE, selected_font=font):
    image = selected_font.render(str(text), True, color)
    screen.blit(image, (x, y))


def draw_button(name, label):
    rect = buttons[name]
    color = BUTTON

    if rect.collidepoint(pygame.mouse.get_pos()):
        color = (75, 130, 245)

    if name == mode and name in ("wall", "start_mode", "goal_mode"):
        color = GREEN

    pygame.draw.rect(
        screen, color, rect, border_radius=9
    )

    image = small.render(label, True, WHITE)

    screen.blit(
        image, image.get_rect(center=rect.center)
    )


def draw_grid():
    for r in range(ROWS):
        for c in range(COLS):
            pos = (r, c)

            rect = pygame.Rect(
                GX + c * CELL,
                GY + r * CELL,
                CELL - 4,
                CELL - 4
            )

            color = CELL_COLOR

            if pos in walls:
                color = WALL_COLOR

            if pos in explored:
                color = YELLOW

            if pos in frontier:
                color = CYAN

            if pos in current_path:
                color = BLUE

            if pos == start:
                color = GREEN

            if pos == goal:
                color = RED

            pygame.draw.rect(
                screen, color, rect, border_radius=6
            )

            if pos == start:
                label = font.render("S", True, BG)
                screen.blit(
                    label, label.get_rect(center=rect.center)
                )

            elif pos == goal:
                label = font.render("G", True, BG)
                screen.blit(
                    label, label.get_rect(center=rect.center)
                )


def draw_comparison():
    draw_text("PERFORMANCE COMPARISON", 670, 520, CYAN)

    if comparison is None:
        draw_text(
            "Press COMPARE to test both heuristics",
            670, 555, MUTED, small
        )
        return

    m = comparison["Manhattan"]
    e = comparison["Euclidean"]

    draw_text(
        f"Manhattan: {m['nodes']} nodes | {m['time']:.3f} ms",
        670, 555, WHITE, small
    )

    draw_text(
        f"Euclidean: {e['nodes']} nodes | {e['time']:.3f} ms",
        670, 580, WHITE, small
    )

    max_nodes = max(m["nodes"], e["nodes"], 1)

    draw_text("Nodes explored", 670, 620, MUTED, small)

    pygame.draw.rect(
        screen, PANEL, (810, 620, 300, 18), border_radius=5
    )

    pygame.draw.rect(
        screen, BLUE,
        (810, 620, int(300 * m["nodes"] / max_nodes), 18),
        border_radius=5
    )

    pygame.draw.rect(
        screen, PANEL, (810, 648, 300, 18), border_radius=5
    )

    pygame.draw.rect(
        screen, PURPLE,
        (810, 648, int(300 * e["nodes"] / max_nodes), 18),
        border_radius=5
    )

    draw_text("M", 780, 618, BLUE, small)
    draw_text("E", 780, 646, PURPLE, small)


def draw_screen():
    screen.fill(BG)

    draw_text(
        "ADVANCED AI MAZE SOLVER",
        35, 30, WHITE, title_font
    )

    draw_text(
        "A* SEARCH | HEURISTICS | PERFORMANCE ANALYTICS",
        38, 82, CYAN, small
    )

    pygame.draw.rect(
        screen, PANEL,
        (20, 120, 590, 650), border_radius=16
    )

    draw_grid()

    pygame.draw.rect(
        screen, PANEL,
        (630, 120, 600, 650), border_radius=16
    )

    draw_text("MAZE EDITOR", 670, 125, CYAN)

    draw_button("wall", "WALL MODE")
    draw_button("start_mode", "SET START")
    draw_button("goal_mode", "SET GOAL")
    draw_button("random", "SOLVABLE RANDOM")

    draw_text("AI SEARCH SETTINGS", 670, 250, CYAN)

    draw_button("heuristic", "HEURISTIC: " + heuristic_type)
    draw_button("search", "START A* SEARCH")

    draw_button("compare", "COMPARE HEURISTICS")
    draw_button("reset", "RESET SEARCH")

    draw_button("save", "SAVE MAZE")
    draw_button("load", "LOAD MAZE")

    draw_button("clear", "CLEAR WALLS")
    draw_button("slower", "SLOWER")
    draw_button("faster", "FASTER")

    draw_text(
        f"Animation Speed: {speed} ms",
        670, 495, WHITE, small
    )

    draw_text("ALGORITHM STATUS", 670, 685, CYAN)
    draw_text(status, 670, 710, WHITE, small)

    draw_text(
        f"Explored Nodes: {explored_count}",
        670, 735, WHITE, small
    )

    draw_text(
        f"Path Cost: {path_cost} | Time: {execution_time:.3f} ms",
        880, 735, WHITE, small
    )

    draw_comparison()

    pygame.display.flip()


def handle_grid_click(pos):
    global start, goal

    x, y = pos

    col = (x - GX) // CELL
    row = (y - GY) // CELL

    if not (0 <= row < ROWS and 0 <= col < COLS):
        return

    cell = (row, col)

    if cell == start or cell == goal:
        return

    if cell in walls and mode == "wall":
        walls.remove(cell)
    elif mode == "wall":
        walls.add(cell)
    elif mode == "start_mode" and cell not in walls:
        start = cell
    elif mode == "goal_mode" and cell not in walls:
        goal = cell

    reset_search()


running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            pos = event.pos

            if (
                GX <= pos[0] < GX + COLS * CELL
                and GY <= pos[1] < GY + ROWS * CELL
            ):
                handle_grid_click(pos)

            for name, rect in buttons.items():

                if not rect.collidepoint(pos):
                    continue

                if name in ("wall", "start_mode", "goal_mode"):
                    reset_search()
                    mode = name

                elif name == "random":
                    random_maze()
                    comparison = None

                elif name == "heuristic":
                    heuristic_type = (
                        "Euclidean"
                        if heuristic_type == "Manhattan"
                        else "Manhattan"
                    )
                    reset_search()

                elif name == "search":
                    start_search()

                elif name == "compare":
                    compare_heuristics()

                elif name == "reset":
                    reset_search()

                elif name == "save":
                    save_maze()

                elif name == "load":
                    load_maze()

                elif name == "clear":
                    walls.clear()
                    reset_search()

                elif name == "slower":
                    speed = min(1000, speed + 50)

                elif name == "faster":
                    speed = max(50, speed - 50)

    if searching and not finished:
        now = pygame.time.get_ticks()

        if now - last_update >= speed:

            if frame_index < len(frames):
                explored, frontier, current_path, status = (
                    frames[frame_index]
                )

                frame_index += 1
                last_update = now

            else:
                searching = False
                finished = True

    draw_screen()

pygame.quit()

