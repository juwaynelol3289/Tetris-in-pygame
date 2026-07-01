import pygame
import random

pygame.init()

# ---------------- SETTINGS ----------------
WIDTH, HEIGHT = 400, 700
PLAY_W = 300
PLAY_H = 600
BLOCK = 30

TOP_X = (WIDTH - PLAY_W) // 2
TOP_Y = 50

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tetris")

FONT = pygame.font.SysFont("arial", 30)

# ---------------- SHAPES ----------------
S = [['.....',
      '.....',
      '..00.',
      '.00..',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '...0.',
      '.....']]

Z = [['.....',
      '.....',
      '.00..',
      '..00.',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '.0...',
      '.....']]

I = [['..0..',
      '..0..',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '0000.',
      '.....',
      '.....',
      '.....']]

O = [['.....',
      '.....',
      '.00..',
      '.00..',
      '.....']]

J = [['.....',
      '.0...',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..00.',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '...0.',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '.00..',
      '.....']]

L = [['.....',
      '...0.',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '..00.',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '.0...',
      '.....'],
     ['.....',
      '.00..',
      '..0..',
      '..0..',
      '.....']]

T = [['.....',
      '..0..',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '..0..',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '..0..',
      '.....']]

SHAPES = [S, Z, I, O, J, L, T]

COLORS = [
    (0, 255, 0),
    (255, 0, 0),
    (0, 255, 255),
    (255, 255, 0),
    (255, 165, 0),
    (0, 0, 255),
    (180, 0, 255)
]


class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.rotation = 0
        self.color = COLORS[SHAPES.index(shape)]


def create_grid(locked={}):
    grid = [[(0, 0, 0) for _ in range(10)] for _ in range(20)]

    for (x, y), color in locked.items():
        if 0 <= y < 20 and 0 <= x < 10:
            grid[y][x] = color

    return grid


def convert(piece):
    positions = []

    shape = piece.shape[
        piece.rotation % len(piece.shape)
    ]

    for i, line in enumerate(shape):
        for j, char in enumerate(line):
            if char == "0":
                positions.append(
                    (piece.x + j - 2,
                     piece.y + i - 4)
                )

    return positions


def valid(piece, grid):
    accepted = [
        (x, y)
        for y in range(20)
        for x in range(10)
        if grid[y][x] == (0, 0, 0)
    ]

    for pos in convert(piece):
        x, y = pos

        if y < 0:
            continue

        if not (0 <= x < 10 and 0 <= y < 20):
            return False

        if pos not in accepted:
            return False

    return True


def clear_rows(grid, locked):
    cleared = 0

    for y in range(19, -1, -1):
        if (0, 0, 0) not in grid[y]:

            cleared += 1

            for x in range(10):
                locked.pop((x, y), None)

            moved = {}

            for (x, yy), c in locked.items():
                if yy < y:
                    moved[(x, yy + 1)] = c
                else:
                    moved[(x, yy)] = c

            locked.clear()
            locked.update(moved)

    return cleared


def draw_grid():
    for y in range(20):
        pygame.draw.line(
            screen,
            (40, 40, 40),
            (TOP_X, TOP_Y + y * BLOCK),
            (TOP_X + PLAY_W, TOP_Y + y * BLOCK)
        )

    for x in range(11):
        pygame.draw.line(
            screen,
            (40, 40, 40),
            (TOP_X + x * BLOCK, TOP_Y),
            (TOP_X + x * BLOCK, TOP_Y + PLAY_H)
        )


def draw_window(grid, score):
    screen.fill((20, 20, 35))

    title = FONT.render(
        "TETRIS",
        True,
        (255, 255, 255)
    )

    screen.blit(title, (120, 10))

    score_text = FONT.render(
        f"Score: {score}",
        True,
        (255, 255, 255)
    )

    screen.blit(score_text, (20, 660))

    for y in range(20):
        for x in range(10):
            pygame.draw.rect(
                screen,
                grid[y][x],
                (
                    TOP_X + x * BLOCK,
                    TOP_Y + y * BLOCK,
                    BLOCK,
                    BLOCK
                )
            )

    draw_grid()

    pygame.draw.rect(
        screen,
        (255, 255, 255),
        (TOP_X, TOP_Y, PLAY_W, PLAY_H),
        3
    )


def draw_next(piece):
    text = FONT.render(
        "Next",
        True,
        (255, 255, 255)
    )

    screen.blit(text, (320, 200))

    shape = piece.shape[
        piece.rotation %
        len(piece.shape)
    ]

    for i, row in enumerate(shape):
        for j, c in enumerate(row):
            if c == "0":
                pygame.draw.rect(
                    screen,
                    piece.color,
                    (
                        320 + j * 20,
                        260 + i * 20,
                        20,
                        20
                    )
                )


def random_piece():
    return Piece(5, 0, random.choice(SHAPES))


def game_over(locked):
    return any(y < 1 for x, y in locked)


def main():
    locked = {}

    current = random_piece()
    nxt = random_piece()

    clock = pygame.time.Clock()

    score = 0

    fall = 0
    speed = 0.5

    run = True

    while run:

        grid = create_grid(locked)

        fall += clock.get_rawtime()
        clock.tick(60)

        if fall / 1000 >= speed:

            fall = 0

            current.y += 1

            if not valid(current, grid):

                current.y -= 1

                for p in convert(current):
                    if p[1] >= 0:
                        locked[p] = current.color

                current = nxt
                nxt = random_piece()

                score += clear_rows(
                    grid,
                    locked
                ) * 100

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_LEFT:
                    current.x -= 1
                    if not valid(current, grid):
                        current.x += 1

                elif event.key == pygame.K_RIGHT:
                    current.x += 1
                    if not valid(current, grid):
                        current.x -= 1

                elif event.key == pygame.K_DOWN:
                    current.y += 1
                    if not valid(current, grid):
                        current.y -= 1

                elif event.key == pygame.K_UP:
                    current.rotation += 1
                    if not valid(current, grid):
                        current.rotation -= 1

        for x, y in convert(current):
            if 0 <= x < 10 and 0 <= y < 20:
                grid[y][x] = current.color

        draw_window(grid, score)
        draw_next(nxt)

        if game_over(locked):

            text = FONT.render(
                "GAME OVER",
                True,
                (255, 50, 50)
            )

            screen.blit(
                text,
                (70, 300)
            )

            pygame.display.update()

            pygame.time.delay(3000)

            run = False

        pygame.display.update()

    pygame.quit()


main()