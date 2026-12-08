import pygame
import random
import heapq
import sys

# =====================================================
# IMMUNE RESPONSE SIMULATION USING A* SEARCH ALGORITHM
# The immune cell automatically hunts and kills pathogens
# =====================================================

pygame.init()

# ---------------- GRID SETTINGS ----------------
GRID_SIZE = 20
CELL_SIZE = 35
GRID_WIDTH = GRID_SIZE * CELL_SIZE
BOTTOM_PANEL_HEIGHT = 125
WINDOW_WIDTH = GRID_WIDTH
WINDOW_HEIGHT = GRID_WIDTH + BOTTOM_PANEL_HEIGHT
FPS = 10

# ---------------- GAME SETTINGS ----------------
INITIAL_PATHOGENS = 5
INITIAL_INFECTED = 8
GAME_TIME = 30

SPREAD_INTERVAL = 5
SPREAD_PROBABILITY = 0.25
INFECTED_CHANCE = 0.20

MOVE_INTERVAL = 0.12

# ---------------- COLORS ----------------
COLOR_BACKGROUND = (25, 25, 25)
COLOR_HEALTHY = (46, 204, 113)
COLOR_INFECTED = (231, 76, 60)
COLOR_PATHOGEN = (155, 89, 182)
COLOR_IMMUNE = (52, 152, 219)
COLOR_PATH = (241, 196, 15)
COLOR_TARGET = (255, 255, 255)
COLOR_TEXT = (255, 255, 255)
COLOR_TIMER = (255, 215, 70)
COLOR_WARNING = (255, 180, 50)


# =====================================================
# A* SEARCH ALGORITHM
# =====================================================

def manhattan_distance(a, b):
    """Estimate the distance between two grid positions."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(start, goal, grid):
    """
    Find the shortest path from the immune cell to a pathogen.

    Red infected cells are obstacles.
    Returns a list of positions forming the path.
    Returns an empty list if no path exists.
    """

    if start == goal:
        return [start]

    open_heap = []
    counter = 0

    # Each entry contains:
    # estimated total cost, actual cost, counter, position, path
    heapq.heappush(
        open_heap,
        (
            manhattan_distance(start, goal),
            0,
            counter,
            start,
            [start]
        )
    )

    best_g = {start: 0}
    closed = set()

    directions = [
        (0, -1),
        (0, 1),
        (-1, 0),
        (1, 0)
    ]

    while open_heap:

        f, g, _, current, path = heapq.heappop(open_heap)

        if current in closed:
            continue

        closed.add(current)

        # Goal reached
        if current == goal:
            return path

        x, y = current

        # Check neighbouring cells
        for dx, dy in directions:

            nx = x + dx
            ny = y + dy

            # Stay inside the grid
            if not (0 <= nx < GRID_SIZE and
                    0 <= ny < GRID_SIZE):
                continue

            neighbor = (nx, ny)

            # Avoid infected cells
            if grid[ny][nx] == "INFECTED":
                continue

            new_g = g + 1

            if neighbor in closed:
                continue

            if new_g < best_g.get(neighbor, float("inf")):

                best_g[neighbor] = new_g
                counter += 1

                h = manhattan_distance(neighbor, goal)
                new_f = new_g + h

                heapq.heappush(
                    open_heap,
                    (
                        new_f,
                        new_g,
                        counter,
                        neighbor,
                        path + [neighbor]
                    )
                )

    return []


# =====================================================
# IMMUNE CELL
# =====================================================

class ImmuneCell:

    def __init__(self):
        self.position = (1, 1)
        self.target = None
        self.path = []
        self.replans = 0
        self.kills = 0


# =====================================================
# MAIN GAME
# =====================================================

class Game:

    def __init__(self):

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption(
            "Immune Response - Autonomous A* Pathfinding"
        )

        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont(
            "Arial", 17, bold=True
        )

        self.small_font = pygame.font.SysFont(
            "Arial", 14
        )

        self.big_font = pygame.font.SysFont(
            "Arial", 36, bold=True
        )

        self.reset()

    # =================================================
    # RESET GAME
    # =================================================

    def reset(self):

        self.grid = [
            ["HEALTHY" for _ in range(GRID_SIZE)]
            for _ in range(GRID_SIZE)
        ]

        self.immune = ImmuneCell()
        self.pathogens = set()

        # Create 5 initial pathogens
        while len(self.pathogens) < INITIAL_PATHOGENS:

            pos = (
                random.randint(12, 18),
                random.randint(5, 18)
            )

            if pos != self.immune.position:
                self.pathogens.add(pos)

        # Create infected cells that act as obstacles
        created = 0

        while created < INITIAL_INFECTED:

            x = random.randrange(GRID_SIZE)
            y = random.randrange(GRID_SIZE)

            pos = (x, y)

            if pos == self.immune.position:
                continue

            if pos in self.pathogens:
                continue

            if self.grid[y][x] != "HEALTHY":
                continue

            self.grid[y][x] = "INFECTED"
            created += 1

        self.total_created = len(self.pathogens)
        self.total_killed = 0
        self.total_infected = INITIAL_INFECTED

        self.start_time = pygame.time.get_ticks()
        self.game_state = "PLAYING"
        self.tick_count = 0
        self.last_move_time = pygame.time.get_ticks()

        self.message = (
            "AUTONOMOUS MODE: IMMUNE CELL IS HUNTING"
        )

        # Automatically choose the first target
        self.choose_target()

    # =================================================
    # TIMER
    # =================================================

    def remaining_time(self):

        elapsed = (
            pygame.time.get_ticks() - self.start_time
        ) / 1000

        return max(0, GAME_TIME - elapsed)

    # =================================================
    # AUTOMATIC TARGET SELECTION USING A*
    # =================================================

    def choose_target(self):

        if self.game_state != "PLAYING":
            return

        # No pathogens remain
        if not self.pathogens:

            self.immune.target = None
            self.immune.path = []

            self.message = "NO PATHOGENS LEFT - TISSUE IS SAFE"
            return

        best_target = None
        best_path = None

        # Calculate an A* route to every pathogen
        for pathogen in list(self.pathogens):

            path = a_star(
                self.immune.position,
                pathogen,
                self.grid
            )

            # Select the reachable pathogen with the
            # shortest route
            if path and (
                best_path is None or
                len(path) < len(best_path)
            ):

                best_target = pathogen
                best_path = path

        # No reachable target found
        if best_target is None:

            self.immune.target = None
            self.immune.path = []

            self.message = (
                "ALL PATHS BLOCKED - RECHECKING..."
            )
            return

        self.immune.target = best_target

        # First path position is the immune cell's
        # current position, so skip it
        self.immune.path = best_path[1:]

        self.message = (
            f"A* FOUND TARGET {best_target} - "
            "MOVING AUTOMATICALLY"
        )

    # =================================================
    # REPLAN PATH IF AN OBSTACLE BLOCKS THE ROUTE
    # =================================================

    def replan(self):

        if self.immune.target not in self.pathogens:

            self.immune.target = None
            self.immune.path = []

            self.choose_target()
            return

        new_path = a_star(
            self.immune.position,
            self.immune.target,
            self.grid
        )

        self.immune.replans += 1

        if new_path:

            self.immune.path = new_path[1:]

            self.message = (
                "ROUTE BLOCKED - A* FOUND A NEW ROUTE"
            )

        else:

            self.immune.target = None
            self.immune.path = []

            self.message = (
                "TARGET UNREACHABLE - "
                "SEARCHING FOR ANOTHER"
            )

            self.choose_target()

    # =================================================
    # AUTOMATIC IMMUNE CELL MOVEMENT
    # =================================================

    def move_immune(self):

        now = pygame.time.get_ticks()

        # Control movement speed
        if now - self.last_move_time < MOVE_INTERVAL * 1000:
            return

        self.last_move_time = now

        # Search again if no target is selected
        if self.immune.target is None:

            self.choose_target()

            if self.immune.target is None:
                return

        # Target may have disappeared
        if self.immune.target not in self.pathogens:

            self.immune.target = None
            self.immune.path = []

            self.choose_target()
            return

        # Check whether an infected cell blocks
        # the planned path
        if any(
            self.grid[y][x] == "INFECTED"
            for x, y in self.immune.path
            if (x, y) != self.immune.target
        ):

            self.replan()
            return

        # If the immune cell has reached the target
        if not self.immune.path:

            if self.immune.position == self.immune.target:
                self.kill_pathogen()
            else:
                self.replan()

            return

        # Move to the next position in the A* path
        next_position = self.immune.path[0]

        nx, ny = next_position

        # Do not move into an infected cell
        if self.grid[ny][nx] == "INFECTED":

            self.replan()
            return

        # Perform one movement step
        self.immune.position = next_position
        self.immune.path.pop(0)

        # Automatically kill pathogen upon arrival
        if self.immune.position == self.immune.target:
            self.kill_pathogen()

    # =================================================
    # KILL PATHOGEN AUTOMATICALLY
    # =================================================

    def kill_pathogen(self):

        target = self.immune.target

        if target is not None and target in self.pathogens:

            self.pathogens.remove(target)

            x, y = target

            # Restore the cell to healthy tissue
            self.grid[y][x] = "HEALTHY"

            self.total_killed += 1
            self.immune.kills += 1

            self.message = (
                "PATHOGEN ELIMINATED! "
                "SEARCHING FOR NEXT TARGET..."
            )

        self.immune.target = None
        self.immune.path = []

        # Immediately find another pathogen
        self.choose_target()

    # =================================================
    # PATHOGEN SPREAD
    # =================================================

    def spread_pathogens(self):

        if self.tick_count % SPREAD_INTERVAL != 0:
            return

        current_pathogens = list(self.pathogens)
        new_pathogens = set()

        immune_position = self.immune.position

        for pathogen in current_pathogens:

            # Each pathogen has a chance to spread
            if random.random() > SPREAD_PROBABILITY:
                continue

            px, py = pathogen

            directions = [
                (0, -1),
                (0, 1),
                (-1, 0),
                (1, 0)
            ]

            random.shuffle(directions)

            for dx, dy in directions:

                nx = px + dx
                ny = py + dy

                if not (
                    0 <= nx < GRID_SIZE and
                    0 <= ny < GRID_SIZE
                ):
                    continue

                new_position = (nx, ny)

                if new_position == immune_position:
                    continue

                if new_position in self.pathogens:
                    continue

                if new_position in new_pathogens:
                    continue

                if self.grid[ny][nx] != "HEALTHY":
                    continue

                # Some spread creates infected obstacles;
                # the rest creates new pathogens
                if random.random() < INFECTED_CHANCE:

                    self.grid[ny][nx] = "INFECTED"
                    self.total_infected += 1

                else:

                    new_pathogens.add(new_position)
                    self.total_created += 1

                break

        self.pathogens.update(new_pathogens)

    # =================================================
    # UPDATE GAME
    # =================================================

    def update(self):

        if self.game_state != "PLAYING":
            return

        self.tick_count += 1

        self.spread_pathogens()
        self.move_immune()

        if self.remaining_time() <= 0:
            self.finish_game()

    # =================================================
    # GAME OVER
    # =================================================

    def finish_game(self):

        if self.game_state != "PLAYING":
            return

        percentage = (
            self.total_killed / self.total_created * 100
            if self.total_created else 0
        )

        if percentage > 50:

            self.game_state = "WIN"
            self.message = "IMMUNE SYSTEM WINS!"

        else:

            self.game_state = "LOSE"
            self.message = "PATHOGENS WIN!"

        self.immune.target = None
        self.immune.path = []

        print("\n========== GAME OVER ==========")
        print("Total Pathogens Created:", self.total_created)
        print("Total Pathogens Killed:", self.total_killed)
        print("Remaining Pathogens:", len(self.pathogens))
        print(f"Kill Percentage: {percentage:.2f}%")
        print("================================")

    # =================================================
    # DRAW GRID
    # =================================================

    def draw_grid(self):

        for y in range(GRID_SIZE):

            for x in range(GRID_SIZE):

                rect = pygame.Rect(
                    x * CELL_SIZE,
                    y * CELL_SIZE,
                    CELL_SIZE - 1,
                    CELL_SIZE - 1
                )

                if self.grid[y][x] == "INFECTED":
                    color = COLOR_INFECTED
                else:
                    color = COLOR_HEALTHY

                pygame.draw.rect(
                    self.screen,
                    color,
                    rect
                )

    # =================================================
    # DRAW A* PATH
    # =================================================

    def draw_path(self):

        for x, y in self.immune.path:

            rect = pygame.Rect(
                x * CELL_SIZE + 12,
                y * CELL_SIZE + 12,
                CELL_SIZE - 24,
                CELL_SIZE - 24
            )

            pygame.draw.rect(
                self.screen,
                COLOR_PATH,
                rect
            )

    # =================================================
    # DRAW PATHOGENS
    # =================================================

    def draw_pathogens(self):

        for x, y in self.pathogens:

            rect = pygame.Rect(
                x * CELL_SIZE + 5,
                y * CELL_SIZE + 5,
                CELL_SIZE - 10,
                CELL_SIZE - 10
            )

            pygame.draw.rect(
                self.screen,
                COLOR_PATHOGEN,
                rect,
                border_radius=7
            )

    # =================================================
    # HIGHLIGHT CURRENT TARGET
    # =================================================

    def draw_target(self):

        if self.immune.target is None:
            return

        x, y = self.immune.target

        rect = pygame.Rect(
            x * CELL_SIZE + 2,
            y * CELL_SIZE + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4
        )

        pygame.draw.rect(
            self.screen,
            COLOR_TARGET,
            rect,
            width=3,
            border_radius=8
        )

    # =================================================
    # DRAW IMMUNE CELL
    # =================================================

    def draw_immune(self):

        x, y = self.immune.position

        rect = pygame.Rect(
            x * CELL_SIZE + 3,
            y * CELL_SIZE + 3,
            CELL_SIZE - 6,
            CELL_SIZE - 6
        )

        pygame.draw.rect(
            self.screen,
            COLOR_IMMUNE,
            rect,
            border_radius=8
        )

        label = self.small_font.render(
            "I",
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            label,
            label.get_rect(center=rect.center)
        )

    # =================================================
    # DRAW INFORMATION PANEL
    # =================================================

    def draw_information(self):

        healthy = sum(
            row.count("HEALTHY")
            for row in self.grid
        )

        infected = sum(
            row.count("INFECTED")
            for row in self.grid
        )

        time_left = self.remaining_time()

        line1 = (
            f"TIME: {time_left:05.1f}s    "
            f"PATHOGENS: {len(self.pathogens)}    "
            f"KILLED: {self.total_killed}"
        )

        line2 = (
            f"CREATED: {self.total_created}    "
            f"INFECTED BLOCKS: {infected}    "
            f"A* REPLANS: {self.immune.replans}"
        )

        line3 = self.message

        line4 = (
            "AUTONOMOUS A* HUNTING    "
            "R = RESTART    ESC = EXIT"
        )

        line5 = f"Healthy Tissue: {healthy}"

        y_positions = [
            GRID_WIDTH + 8,
            GRID_WIDTH + 35,
            GRID_WIDTH + 58,
            GRID_WIDTH + 82,
            GRID_WIDTH + 103
        ]

        lines = [
            (line1, y_positions[0], self.font, COLOR_TIMER),
            (line2, y_positions[1], self.small_font, COLOR_TEXT),
            (line3, y_positions[2], self.small_font, COLOR_WARNING),
            (line4, y_positions[3], self.small_font, COLOR_TEXT),
            (line5, y_positions[4], self.small_font, COLOR_TEXT)
        ]

        for text, y, font, color in lines:

            surface = font.render(
                text,
                True,
                color
            )

            self.screen.blit(surface, (10, y))

    # =================================================
    # DRAW GAME OVER SCREEN
    # =================================================

    def draw_game_over(self):

        if self.game_state == "PLAYING":
            return

        overlay = pygame.Surface(
            (WINDOW_WIDTH, GRID_WIDTH)
        )

        overlay.set_alpha(190)
        overlay.fill((0, 0, 0))

        self.screen.blit(overlay, (0, 0))

        if self.game_state == "WIN":
            title = "IMMUNE SYSTEM WINS!"
        else:
            title = "PATHOGENS WIN!"

        title_surface = self.big_font.render(
            title,
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            title_surface,
            title_surface.get_rect(
                center=(WINDOW_WIDTH // 2, 250)
            )
        )

        score = self.font.render(
            f"Created: {self.total_created}    "
            f"Killed: {self.total_killed}",
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            score,
            score.get_rect(
                center=(WINDOW_WIDTH // 2, 305)
            )
        )

        percentage = (
            self.total_killed / self.total_created * 100
            if self.total_created else 0
        )

        result = self.font.render(
            f"Pathogens eliminated: {percentage:.1f}%",
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            result,
            result.get_rect(
                center=(WINDOW_WIDTH // 2, 345)
            )
        )

        restart = self.font.render(
            "Press R to play again",
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            restart,
            restart.get_rect(
                center=(WINDOW_WIDTH // 2, 400)
            )
        )

    # =================================================
    # DRAW EVERYTHING
    # =================================================

    def draw(self):

        self.screen.fill(COLOR_BACKGROUND)

        self.draw_grid()
        self.draw_path()
        self.draw_pathogens()
        self.draw_target()
        self.draw_immune()
        self.draw_information()
        self.draw_game_over()

        pygame.display.flip()

    # =================================================
    # MAIN GAME LOOP
    # =================================================

    def run(self):

        running = True

        while running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_r:
                        self.reset()

                    elif event.key == pygame.K_ESCAPE:
                        running = False

            self.update()
            self.draw()

            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


# =====================================================
# START GAME
# =====================================================

if __name__ == "__main__":
    Game().run()
