import pygame
import heapq
import random
import time
import json
import csv

pygame.init()

# ================= WINDOW =================
WIDTH, HEIGHT = 1450, 950
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Maze Solver - Professional Analytics")
clock = pygame.time.Clock()

# ================= COLORS =================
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

# ================= FONTS =================
title_font = pygame.font.SysFont("arial", 30, bold=True)
font = pygame.font.SysFont("arial", 19)
small = pygame.font.SysFont("arial", 15)

# ================= GRID =================
ROWS, COLS = 10, 10
GX, GY = 45, 150

start = (0, 0)
goal = (9, 9)
walls = set()

heuristic_type = "Manhattan"
mode = "wall"
speed = 150

frames = []
frame_index = 0
last_update = 0
searching = False
finished = False

explored = set()
frontier = set()
current_path = []
final_path = []

status = "Ready to search"
path_cost = 0
explored_count = 0
execution_time = 0.0

comparison = None
history = []


def cell_size():
    return min(55, 690 // ROWS, 690 // COLS)


def heuristic(a, b, kind):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])

    if kind == "Euclidean":
        return (dx * dx + dy * dy) ** 0.5

    return dx + dy


# ================= A* ALGORITHM =================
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


# ================= RESET =================
def reset_search():
    global frames, frame_index, searching, finished
    global explored, frontier, current_path, final_path
    global path_cost, explored_count, execution_time, status

    frames = []
    frame_index = 0
    searching = False
    finished = False

    explored = set()
    frontier = set()
    current_path = []
    final_path = []

    path_cost = 0
    explored_count = 0
    execution_time = 0.0

    status = "Ready to search"


# ================= START SEARCH =================
def start_search():
    global frames, searching, finished
    global final_path, path_cost, explored_count
    global execution_time, status, last_update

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
    searching = True
    finished = False
    last_update = pygame.time.get_ticks()
    status = "AI is searching..."


# ================= COMPARISON =================
def compare_heuristics():
    global comparison, status

    results = {}

    for kind in ("Manhattan", "Euclidean"):
        node_results = []
        time_results = []
        costs = []

        # Five independent test runs
        for _ in range(5):
            path, nodes, elapsed, _ = solve(kind)

            node_results.append(nodes)
            time_results.append(elapsed)

            if path:
                costs.append(len(path) - 1)

        results[kind] = {
            "nodes": sum(node_results) / 5,
            "time": sum(time_results) / 5,
            "cost": costs[0] if costs else None
        }

        history.append({
            "maze_size": f"{ROWS}x{COLS}",
            "heuristic": kind,
            "average_nodes": results[kind]["nodes"],
            "average_time_ms": results[kind]["time"],
            "path_cost": results[kind]["cost"],
            "test_runs": 5
        })

    comparison = results
    status = "5-run comparison completed"


# ================= RANDOM MAZE =================
def random_maze():
    global walls, status

    reset_search()

    for attempt in range(200):
        candidate = set()

        for r in range(ROWS):
            for c in range(COLS):
                pos = (r, c)

                if pos in (start, goal):
                    continue

                if random.random() < 0.25:
                    candidate.add(pos)

        walls = candidate

        path, _, _, _ = solve("Manhattan")

        if path:
            status = "Solvable random maze created"
            return

    walls = set()
    status = "Open maze created"


# ================= CHANGE SIZE =================
def change_size(size):
    global ROWS, COLS, start, goal, walls
    global comparison

    ROWS = size
    COLS = size

    start = (0, 0)
    goal = (ROWS - 1, COLS - 1)

    walls = set()
    comparison = None
    reset_search()


# ================= SAVE / LOAD =================
def save_maze():
    global status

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

        status = "Maze saved successfully"
    except Exception as error:
        status = "Save error: " + str(error)


def load_maze():
    global ROWS, COLS, start, goal, walls, status

    try:
        with open("maze_saved.json", "r") as file:
            data = json.load(file)

        rows = int(data["rows"])
        cols = int(data["cols"])

        if rows not in (10, 20, 30) or cols != rows:
            status = "Invalid maze size"
            return

        new_start = tuple(data["start"])
        new_goal = tuple(data["goal"])
        new_walls = {
            tuple(cell) for cell in data["walls"]
        }

        if not (
            0 <= new_start[0] < rows
            and 0 <= new_start[1] < cols
            and 0 <= new_goal[0] < rows
            and 0 <= new_goal[1] < cols
        ):
            status = "Invalid saved coordinates"
            return

        if new_start in new_walls or new_goal in new_walls:
            status = "Invalid saved walls"
            return

        if any(
            not (0 <= r < rows and 0 <= c < cols)
            for r, c in new_walls
        ):
            status = "Invalid wall coordinates"
            return

        ROWS = rows
        COLS = cols
        start = new_start
        goal = new_goal
        walls = new_walls

        reset_search()
        status = "Maze loaded successfully"

    except FileNotFoundError:
        status = "No saved maze found"
    except Exception as error:
        status = "Load error: " + str(error)


# ================= CSV EXPORT =================
def export_csv():
    global status

    if not history:
        status = "Run COMPARE before exporting"
        return

    try:
        with open(
            "maze_performance_history.csv",
            "w",
            newline=""
        ) as file:

            fields = [
                "maze_size",
                "heuristic",
                "average_nodes",
                "average_time_ms",
                "path_cost",
                "test_runs"
            ]

            writer = csv.DictWriter(
                file, fieldnames=fields
            )

            writer.writeheader()
            writer.writerows(history)

        status = "CSV exported successfully"

    except Exception as error:
        status = "CSV error: " + str(error)


# ================= DRAWING =================
def draw_text(text, x, y, color=WHITE, selected_font=font):
    image = selected_font.render(str(text), True, color)
    screen.blit(image, (x, y))


def draw_button(rect, label, active=False):
    color = GREEN if active else BUTTON

    if rect.collidepoint(pygame.mouse.get_pos()):
        color = (75, 130, 245)

    pygame.draw.rect(
        screen, color, rect, border_radius=8
    )

    image = small.render(label, True, WHITE)

    screen.blit(
        image, image.get_rect(center=rect.center)
    )


def draw_grid():
    size = cell_size()

    for r in range(ROWS):
        for c in range(COLS):
            pos = (r, c)

            rect = pygame.Rect(
                GX + c * size,
                GY + r * size,
                size - 3,
                size - 3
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
                screen, color, rect, border_radius=4
            )

            if size >= 35:
                if pos == start:
                    label = font.render("S", True, BG)
                    screen.blit(
                        label,
                        label.get_rect(center=rect.center)
                    )
                elif pos == goal:
                    label = font.render("G", True, BG)
                    screen.blit(
                        label,
                        label.get_rect(center=rect.center)
                    )


# ================= UI LAYOUT =================
size_buttons = {
    10: pygame.Rect(820, 155, 105, 42),
    20: pygame.Rect(935, 155, 105, 42),
    30: pygame.Rect(1050, 155, 105, 42)
}

heuristic_button = pygame.Rect(820, 220, 335, 42)
search_button = pygame.Rect(820, 275, 335, 45)

compare_button = pygame.Rect(820, 335, 335, 42)
reset_button = pygame.Rect(820, 390, 160, 42)
random_button = pygame.Rect(995, 390, 160, 42)

save_button = pygame.Rect(820, 445, 160, 42)
load_button = pygame.Rect(995, 445, 160, 42)

clear_button = pygame.Rect(820, 500, 160, 42)
export_button = pygame.Rect(995, 500, 160, 42)

wall_button = pygame.Rect(820, 565, 105, 42)
start_button = pygame.Rect(935, 565, 105, 42)
goal_button = pygame.Rect(1050, 565, 105, 42)


def draw_comparison():
    draw_text("PERFORMANCE HISTORY", 820, 630, CYAN)

    if comparison is None:
        draw_text(
            "Run Compare to see average results",
            820, 665, MUTED, small
        )
        return

    m = comparison["Manhattan"]
    e = comparison["Euclidean"]

    draw_text(
        f"Manhattan: {m['nodes']:.1f} nodes | {m['time']:.3f} ms",
        820, 665, WHITE, small
    )

    draw_text(
        f"Euclidean: {e['nodes']:.1f} nodes | {e['time']:.3f} ms",
        820, 690, WHITE, small
    )

    max_nodes = max(m["nodes"], e["nodes"], 1)

    draw_text("M", 820, 725, BLUE, small)
    pygame.draw.rect(
        screen, BLUE,
        (850, 725, int(300 * m["nodes"] / max_nodes), 14),
        border_radius=4
    )

    draw_text("E", 820, 750, PURPLE, small)
    pygame.draw.rect(
        screen, PURPLE,
        (850, 750, int(300 * e["nodes"] / max_nodes), 14),
        border_radius=4
    )


def draw_screen():
    screen.fill(BG)

    draw_text(
        "PROFESSIONAL AI MAZE SOLVER",
        35, 30, WHITE, title_font
    )

    draw_text(
        "A* SEARCH | MAZE EDITOR | PERFORMANCE ANALYTICS",
        38, 82, CYAN, small
    )

    pygame.draw.rect(
        screen, PANEL,
        (20, 120, 750, 800), border_radius=15
    )

    pygame.draw.rect(
        screen, PANEL,
        (790, 120, 640, 800), border_radius=15
    )

    draw_grid()

    draw_text("MAZE SIZE", 820, 125, CYAN)

    for size, rect in size_buttons.items():
        draw_button(
            rect,
            f"{size} x {size}",
            ROWS == size
        )

    draw_text("AI SEARCH SETTINGS", 820, 200, CYAN)
    draw_button(
        heuristic_button,
        "HEURISTIC: " + heuristic_type
    )

    draw_button(search_button, "START A* SEARCH")
    draw_button(compare_button, "COMPARE (5 RUNS)")

    draw_button(reset_button, "RESET SEARCH")
    draw_button(random_button, "SOLVABLE RANDOM")

    draw_button(save_button, "SAVE MAZE")
    draw_button(load_button, "LOAD MAZE")

    draw_button(clear_button, "CLEAR WALLS")
    draw_button(export_button, "EXPORT CSV")

    draw_text("EDITOR MODE", 820, 545, CYAN)

    draw_button(wall_button, "WALL", mode == "wall")
    draw_button(start_button, "START", mode == "start_mode")
    draw_button(goal_button, "GOAL", mode == "goal_mode")

    draw_text(
        f"Animation Speed: {speed} ms",
        820, 610, MUTED, small
    )

    draw_text("PERFORMANCE HISTORY", 820, 630, CYAN)

    if comparison is None:
        draw_text(
            "Run Compare to see average results",
            820, 665, MUTED, small
        )
    else:
        m = comparison["Manhattan"]
        e = comparison["Euclidean"]

        draw_text(
            f"Manhattan: {m['nodes']:.1f} nodes | {m['time']:.3f} ms",
            820, 665, WHITE, small
        )

        draw_text(
            f"Euclidean: {e['nodes']:.1f} nodes | {e['time']:.3f} ms",
            820, 690, WHITE, small
        )

        max_nodes = max(m["nodes"], e["nodes"], 1)

        draw_text("M", 820, 725, BLUE, small)
        pygame.draw.rect(
            screen, BLUE,
            (850, 725, int(300 * m["nodes"] / max_nodes), 14),
            border_radius=4
        )

        draw_text("E", 820, 750, PURPLE, small)
        pygame.draw.rect(
            screen, PURPLE,
            (850, 750, int(300 * e["nodes"] / max_nodes), 14),
            border_radius=4
        )

    draw_text("ALGORITHM STATUS", 820, 790, CYAN)
    draw_text(status, 820, 820, WHITE, small)

    cost = len(final_path) - 1 if final_path else 0

    draw_text(
        f"Nodes: {explored_count} | Path: {cost} | Time: {execution_time:.3f} ms",
        820, 850, WHITE, small
    )

    pygame.display.flip()


# ================= GRID EDITING =================
def handle_grid_click(pos):
    global start, goal

    size = cell_size()

    col = (pos[0] - GX) // size
    row = (pos[1] - GY) // size

    if not (0 <= row < ROWS and 0 <= col < COLS):
        return

    cell = (row, col)

    if cell == start or cell == goal:
        return

    if mode == "wall":
        if cell in walls:
            walls.remove(cell)
        else:
            walls.add(cell)

    elif mode == "start_mode" and cell not in walls:
        start = cell

    elif mode == "goal_mode" and cell not in walls:
        goal = cell

    reset_search()


# ================= MAIN LOOP =================
running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos

            size = cell_size()

            if (
                GX <= pos[0] < GX + COLS * size
                and GY <= pos[1] < GY + ROWS * size
            ):
                handle_grid_click(pos)

            for grid_size, rect in size_buttons.items():
                if rect.collidepoint(pos):
                    change_size(grid_size)

            if heuristic_button.collidepoint(pos):
                heuristic_type = (
                    "Euclidean"
                    if heuristic_type == "Manhattan"
                    else "Manhattan"
                )
                reset_search()

            elif search_button.collidepoint(pos):
                start_search()

            elif compare_button.collidepoint(pos):
                compare_heuristics()

            elif reset_button.collidepoint(pos):
                reset_search()

            elif random_button.collidepoint(pos):
                random_maze()

            elif save_button.collidepoint(pos):
                save_maze()

            elif load_button.collidepoint(pos):
                load_maze()

            elif clear_button.collidepoint(pos):
                walls.clear()
                reset_search()

            elif export_button.collidepoint(pos):
                export_csv()

            elif wall_button.collidepoint(pos):
                mode = "wall"

            elif start_button.collidepoint(pos):
                mode = "start_mode"

            elif goal_button.collidepoint(pos):
                mode = "goal_mode"

    # ANIMATION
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
