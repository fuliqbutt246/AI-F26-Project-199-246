import pygame

CELL = 50  # size of one square in pixels

COLORS = {
    "#": (60, 60, 60),     # wall
    ".": (230, 230, 230),  # empty path
    "A": (80, 160, 255),   # agent start
    "V": (60, 200, 90),    # victim
    "F": (240, 90, 40),    # fire (hazard)
}


def load_map(path):
    with open(path) as f:
        return [line.rstrip("\n") for line in f if line.strip()]


def draw_map(screen, grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            rect = pygame.Rect(c * CELL, r * CELL, CELL, CELL)
            pygame.draw.rect(screen, COLORS.get(ch, (255, 0, 255)), rect)
            pygame.draw.rect(screen, (150, 150, 150), rect, 1)


def main():
    grid = load_map("maps/map1.txt")
    pygame.init()
    screen = pygame.display.set_mode((len(grid[0]) * CELL, len(grid) * CELL))
    pygame.display.set_caption("Rescue Arena")
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        draw_map(screen, grid)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()