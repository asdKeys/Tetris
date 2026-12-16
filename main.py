import pygame
import random
import sys
pygame.init()
CELL = 28
COLS = 10
ROWS = 20
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL
WIDTH = 500
HEIGHT = 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TETRIS")
clock = pygame.time.Clock()
BLACK = (12, 14, 28)
WHITE = (245, 245, 255)
GRAY = (45, 49, 70)
CYAN = (0, 230, 240)
PURPLE = (165, 80, 255)
YELLOW = (255, 220, 40)
GREEN = (50, 230, 120)
RED = (255, 65, 90)
BLUE = (65, 120, 255)
ORANGE = (255, 155, 45)
COLORS = [
    CYAN, BLUE, ORANGE, YELLOW,
    GREEN, PURPLE, RED
]
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 0, 0],
     [1, 1, 1]],
    [[0, 0, 1],
     [1, 1, 1]],
    [[1, 1],
     [1, 1]],
    [[0, 1, 1],
     [1, 1, 0]],
    [[0, 1, 0],
     [1, 1, 1]],
    [[1, 1, 0],
     [0, 1, 1]]
]
FONT = pygame.font.SysFont("arial", 25, bold=True)
BIG_FONT = pygame.font.SysFont("arial", 42, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 17)
def new_piece():
    index = random.randrange(len(SHAPES))
    shape = [row[:] for row in SHAPES[index]]
    return {
        "shape": shape,
        "color": COLORS[index],
        "x": COLS // 2 - len(shape[0]) // 2,
        "y": 0
    }

def make_board():
    return [[None for _ in range(COLS)]
            for _ in range(ROWS)]

def valid(piece, board, dx=0, dy=0, shape=None):
    shape = shape if shape is not None else piece["shape"]
    for r, row in enumerate(shape):
        for c, value in enumerate(row):
            if not value:
                continue
            x = piece["x"] + c + dx
            y = piece["y"] + r + dy

            if x < 0 or x >= COLS or y >= ROWS:
                return False

            if y >= 0 and board[y][x] is not None:
                return False
    return True

def rotate(piece, board):
    rotated = [
        list(row)
        for row in zip(*piece["shape"][::-1])
    ]
    if valid(piece, board, shape=rotated):
        piece["shape"] = rotated

def lock_piece(piece, board):
    for r, row in enumerate(piece["shape"]):
        for c, value in enumerate(row):
            if value:
                x = piece["x"] + c
                y = piece["y"] + r
                if 0 <= y < ROWS:
                    board[y][x] = piece["color"]

def clear_lines(board):
    remaining = [
        row for row in board
        if any(cell is None for cell in row)
    ]
    cleared = ROWS - len(remaining)
    for _ in range(cleared):
        remaining.insert(0, [None] * COLS)
    return remaining, cleared
def draw_block(x, y, color, size=CELL):
    rect = pygame.Rect(
        x * size, y * size, size, size
    )
    pygame.draw.rect(screen, color, rect, border_radius=5)
    pygame.draw.rect(
        screen, (255, 255, 255), rect, 1,
        border_radius=5
    )

def draw_board(board, piece):
    screen.fill(BLACK)
    pygame.draw.rect(
        screen, (20, 23, 42),
        (20, 20, BOARD_W, BOARD_H),
        border_radius=5
    )
    for x in range(COLS + 1):
        pygame.draw.line(
            screen, GRAY,
            (20 + x * CELL, 20),
            (20 + x * CELL, 20 + BOARD_H)
        )
    for y in range(ROWS + 1):
        pygame.draw.line(
            screen, GRAY,
            (20, 20 + y * CELL),
            (20 + BOARD_W, 20 + y * CELL)
        )
    for y in range(ROWS):
        for x in range(COLS):
            color = board[y][x]
            if color:
                rect = pygame.Rect(
                    20 + x * CELL,
                    20 + y * CELL,
                    CELL, CELL
                )
                pygame.draw.rect(
                    screen, color, rect,
                    border_radius=5
                )
                pygame.draw.rect(
                    screen, WHITE, rect, 1,
                    border_radius=5
                )
    for r, row in enumerate(piece["shape"]):
        for c, value in enumerate(row):
            if value:
                x = piece["x"] + c
                y = piece["y"] + r
                if y >= 0:
                    rect = pygame.Rect(
                        20 + x * CELL,
                        20 + y * CELL,
                        CELL, CELL
                    )
                    pygame.draw.rect(
                        screen, piece["color"],
                        rect, border_radius=5
                    )
                    pygame.draw.rect(
                        screen, WHITE, rect, 1,
                        border_radius=5
                    )
                    
def draw_text(text, x, y, font=FONT, color=WHITE):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))

def draw_panel(score, lines, level, next_piece):
    draw_text("TETRIS", 330, 30, BIG_FONT, CYAN)
    pygame.draw.line(
        screen, GRAY, (320, 90), (480, 90), 2
    )
    draw_text("SCORE", 330, 115, SMALL_FONT)
    draw_text(score, 330, 140, FONT, YELLOW)
    draw_text("LINES", 330, 195, SMALL_FONT)
    draw_text(lines, 330, 220, FONT, GREEN)
    draw_text("LEVEL", 330, 275, SMALL_FONT)
    draw_text(level, 330, 300, FONT, CYAN)
    draw_text("NEXT", 330, 360, SMALL_FONT)
    for r, row in enumerate(next_piece["shape"]):
        for c, value in enumerate(row):
            if value:
                rect = pygame.Rect(
                    345 + c * 24,
                    400 + r * 24,
                    23, 23
                )
                pygame.draw.rect(
                    screen, next_piece["color"],
                    rect, border_radius=4
                )
    pygame.draw.line(
        screen, GRAY, (320, 500), (480, 500), 2
    )
    draw_text("CONTROLS", 330, 515, SMALL_FONT, CYAN)
    draw_text("Arrows: Move", 330, 540, SMALL_FONT)
    draw_text("UP: Rotate", 330, 562, SMALL_FONT)
    draw_text("SPACE: Drop", 330, 584, SMALL_FONT)

def reset_game():
    return make_board(), new_piece(), new_piece(), 0, 0, 1, False
board, current, following, score, lines, level, game_over = reset_game()
fall_timer = 0
paused = False
running = True
while running:
    dt = clock.tick(60)
    fall_timer += dt
    fall_speed = max(100, 650 - (level - 1) * 50)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if game_over:
                if event.key == pygame.K_r:
                    board, current, following, score, lines, level, game_over = reset_game()
                    paused = False
                    fall_timer = 0
            else:
                if event.key == pygame.K_p:
                    paused = not paused
                elif not paused:
                    if event.key == pygame.K_LEFT:
                        if valid(current, board, dx=-1):
                            current["x"] -= 1
                    elif event.key == pygame.K_RIGHT:
                        if valid(current, board, dx=1):
                            current["x"] += 1
                    elif event.key == pygame.K_UP:
                        rotate(current, board)
                    elif event.key == pygame.K_DOWN:
                        if valid(current, board, dy=1):
                            current["y"] += 1
                            score += 1
                    elif event.key == pygame.K_SPACE:
                        while valid(current, board, dy=1):
                            current["y"] += 1
                            score += 2
                        fall_timer = fall_speed
    if not paused and not game_over:
        if fall_timer >= fall_speed:
            fall_timer = 0
            if valid(current, board, dy=1):
                current["y"] += 1
            else:
                lock_piece(current, board)
                board, cleared = clear_lines(board)
                if cleared:
                    points = [0, 100, 300, 500, 800]
                    score += points[cleared] * level
                    lines += cleared
                    level = lines // 10 + 1
                current = following
                following = new_piece()
                if not valid(current, board):
                    game_over = True
    draw_board(board, current)
    draw_panel(score, lines, level, following)
    if paused:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        draw_text("PAUSED", 150, 250, BIG_FONT, YELLOW)
        draw_text("Press P to continue", 135, 310, FONT)
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        draw_text("GAME OVER", 105, 210, BIG_FONT, RED)
        draw_text("Score: " + str(score), 175, 280, FONT)
        draw_text("Press R to restart", 125, 340, FONT, CYAN)
    pygame.display.flip()
pygame.quit()
sys.exit()


