import pygame
import heapq

pygame.init()

maze = [
    ['S', 0, 0, 1, 0],
    [1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 'G']
]

start = (0, 0)
goal = (4, 4)

CELL = 100
WIDTH = 500
HEIGHT = 570

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("A* Maze Solver - Animation")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GREEN = (0, 200, 0)
RED = (220, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 220, 0)
LIGHT_BLUE = (150, 210, 255)
GRAY = (180, 180, 180)

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def draw_grid(explored, frontier, path, message):

    screen.fill(WHITE)

    for r in range(5):
        for c in range(5):

            pos = (r, c)
            rect = pygame.Rect(c*CELL, r*CELL, CELL, CELL)

            if maze[r][c] == 1:
                color = BLACK
            elif pos == start:
                color = GREEN
            elif pos == goal:
                color = RED
            elif pos in path:
                color = BLUE
            elif pos in explored:
                color = YELLOW
            elif pos in frontier:
                color = LIGHT_BLUE
            else:
                color = WHITE

            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRAY, rect, 2)

    text = font.render(message, True, BLACK)
    screen.blit(text, (10, 510))

    pygame.display.update()

def astar():

    open_list = [(heuristic(start, goal), start)]
    came_from = {}
    g_score = {start: 0}

    explored = set()
    frontier = {start}

    directions = [(-1,0), (1,0), (0,-1), (0,1)]

    while open_list:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

        f, current = heapq.heappop(open_list)

        if current in explored:
            continue

        frontier.discard(current)

        if current == goal:

            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]

            path.append(start)
            path.reverse()

            return path, explored

        explored.add(current)

        draw_grid(
            explored,
            frontier,
            [],
            "A* Searching..."
        )

        pygame.time.delay(250)

        for dr, dc in directions:

            nr = current[0] + dr
            nc = current[1] + dc
            neighbor = (nr, nc)

            if not (0 <= nr < 5 and 0 <= nc < 5):
                continue

            if maze[nr][nc] == 1:
                continue

            if neighbor in explored:
                continue

            new_g = g_score[current] + 1

            if new_g < g_score.get(neighbor, float('inf')):

                came_from[neighbor] = current
                g_score[neighbor] = new_g

                new_f = new_g + heuristic(neighbor, goal)

                heapq.heappush(open_list, (new_f, neighbor))
                frontier.add(neighbor)

    return None, explored


path, explored = astar()

if path:

    animated_path = []

    for cell in path:
        animated_path.append(cell)

        draw_grid(
            explored,
            set(),
            animated_path,
            "Shortest Path Found!"
        )

        pygame.time.delay(300)

    cost = len(path) - 1
    message = f"Shortest Path Cost: {cost}"

else:
    message = "No Path Found!"

draw_grid(explored, set(), path or [], message)

print(message)
print("Path:", path)

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    clock.tick(30)

pygame.quit()
