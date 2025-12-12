import pygame
import random
import sys
import math
import os

pygame.init()

WIDTH, HEIGHT = 500, 700
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ball Catcher Game")

FPS = 60
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BLUE = (110, 180, 255)
BLUE = (30, 90, 180)
CREAM = (255, 248, 230)
GOLD = (255, 215, 0)
GOLD_LIGHT = (255, 240, 150)
PINK = (255, 120, 160)
PINK_LIGHT = (255, 180, 200)
PURPLE = (180, 140, 255)
CYAN = (150, 240, 255)
GREEN = (90, 220, 130)
GREY = (40, 40, 50)
RED = (230, 80, 80)

def load_highscore():
    if not os.path.exists("highscore.txt"):
        return 0
    try:
        with open("highscore.txt", "r") as f:
            return int(f.read().strip())
    except:
        return 0

def save_highscore(score):
    with open("highscore.txt", "w") as f:
        f.write(str(score))

HIGH_SCORE = load_highscore()

bucket_width = 90
bucket_height = 25
bucket_speed = 8

score = 0
max_lives = 10
lives = float(max_lives)
life_loss_rate = 0.2

ball_speed = 4
freeze_active = False
freeze_end_time = 0
shield_active = False

balls = []
sparkles = []         
floating_texts = []   

def draw_gradient_background():
    for i in range(HEIGHT):
        color = (40, 70 + i // 15, 120 + i // 10)
        pygame.draw.line(WIN, color, (0, i), (WIDTH, i))

def draw_text(text, size, x, y, color=WHITE, center=False):
    font = pygame.font.SysFont("bahnschrift", size)
    lbl = font.render(text, True, color)
    if center:
        WIN.blit(lbl, lbl.get_rect(center=(x, y)))
    else:
        WIN.blit(lbl, (x, y))

button_scale = {}

def animated_button(text, x, y, w, h, hover_color, normal_color, key):
    global button_scale

    if key not in button_scale:
        button_scale[key] = 1.0

    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()

    hovering = (x < mouse[0] < x + w and y < mouse[1] < y + h)
    if hovering:
        button_scale[key] = min(1.12, button_scale[key] + 0.03)
    else:
        button_scale[key] = max(1.00, button_scale[key] - 0.03)

    scale = button_scale[key]

    draw_w = int(w * scale)
    draw_h = int(h * scale)
    draw_x = x - (draw_w - w) // 2
    draw_y = y - (draw_h - h) // 2

    pygame.draw.rect(
        WIN,
        hover_color if hovering else normal_color,
        (draw_x, draw_y, draw_w, draw_h),
        border_radius=12
    )

    draw_text(text, 30, draw_x + draw_w // 2, draw_y + draw_h // 2, WHITE, center=True)

    return click[0] and hovering
def add_floating_text(x, y, text, color):
    floating_texts.append([x, y, text, 255, color])

def draw_floating_texts():
    font = pygame.font.SysFont("bahnschrift", 24)
    for ft in floating_texts:
        x, y, text, alpha, color = ft
        surf = font.render(text, True, color)
        surf.set_alpha(max(0, min(255, alpha)))
        WIN.blit(surf, (x, y))
        ft[1] -= 1          
        ft[3] -= 4          
    
    floating_texts[:] = [ft for ft in floating_texts if ft[3] > 0]

def spawn_ball():
    x = random.randint(25, WIDTH - 25)
    size = random.randint(20, 35)
    kind = random.choices(
        ["normal", "fast", "bonus", "heart", "freeze", "shield"],
        weights=[55, 15, 10, 7, 6, 7]
    )[0]
    balls.append([x, -10, size, kind])

def draw_bucket(x):
    pygame.draw.rect(WIN, CREAM, (x, HEIGHT - 70, bucket_width, bucket_height), border_radius=12)

def draw_balls():
    t = pygame.time.get_ticks()
    for x, y, size, kind in balls:

        if kind == "bonus":
            pygame.draw.circle(WIN, GOLD_LIGHT, (x, y), size + 5)
            pygame.draw.circle(WIN, GOLD, (x, y), size)

        elif kind == "heart":
            pulse = 2 * math.sin(t / 200)
            r = int(size + pulse)
            pygame.draw.circle(WIN, PINK, (x, y), r)
            pygame.draw.circle(WIN, PINK_LIGHT, (x, y), r - 5)

        elif kind == "freeze":
            pygame.draw.circle(WIN, CYAN, (x, y), size + 3)
            pygame.draw.circle(WIN, WHITE, (x, y), size - 3)

        elif kind == "shield":
            pygame.draw.circle(WIN, PURPLE, (x, y), size)
            pygame.draw.circle(WIN, WHITE, (x, y), size - 5, width=2)

        elif kind == "fast":
            pygame.draw.circle(WIN, BLUE, (x, y), size)

        else:
            pygame.draw.circle(WIN, WHITE, (x, y), size)

def create_sparkle(x, y, color=GOLD, count=10):
    for _ in range(count):
        sparkles.append([
            x,
            y,
            random.randint(2, 5),
            random.randint(-3, 3),
            random.randint(-3, 3),
            12,          # life
            color
        ])

def create_heart_particles(x, y):
    for _ in range(14):
        sparkles.append([
            x,
            y,
            random.randint(2, 5),
            random.randint(-3, 3),
            random.randint(-3, 3),
            14,
            random.choice([PINK, PINK_LIGHT])
        ])

def draw_sparkles():
    for sp in sparkles:
        x, y, r, vx, vy, life, color = sp
        pygame.draw.circle(WIN, color, (int(x), int(y)), r)
        sp[0] += vx
        sp[1] += vy
        sp[5] -= 1
    sparkles[:] = [s for s in sparkles if s[5] > 0]

def draw_life_bar():
    bar_w = 250
    ratio = lives / max_lives
    pygame.draw.rect(WIN, GREY, (20, 60, bar_w, 18), border_radius=10)
    pygame.draw.rect(WIN, GREEN, (20, 60, bar_w * ratio, 18), border_radius=10)
    pygame.draw.rect(WIN, WHITE, (20, 60, bar_w, 18), 2, border_radius=10)

def draw_hud():
    draw_text(f"Score: {score}", 28, 20, 20)
    draw_life_bar()
    draw_text(
        f"Shield: {'ON' if shield_active else 'OFF'}",
        20, 320, 20,
        GREEN if shield_active else LIGHT_BLUE
    )
    if freeze_active:
        draw_text("FREEZE ACTIVE!", 22, 330, 50, CYAN)

def instructions_screen():
    while True:
        clock.tick(30)
        WIN.fill((15, 20, 30))

        draw_text("HOW TO PLAY", 48, 60, 130, GOLD)

        pygame.draw.rect(WIN, (20, 25, 40), (40, 180, 420, 360), border_radius=18)
        pygame.draw.rect(WIN, WHITE, (40, 180, 420, 360), 2, border_radius=18)

        draw_text("→ Use arrow keys to move", 26, 60, 220)
        draw_text("→ Catch balls to score", 26, 60, 255)
        draw_text("→ Bonus ball = +5", 26, 60, 290)
        draw_text("→ Heart ball = +1 life", 26, 60, 325)
        draw_text("→ Shield = blocks a miss", 26, 60, 360)
        draw_text("→ Freeze = slow motion", 26, 60, 395)
        draw_text("→ Fast ball = fast drop", 26, 60, 430)
        draw_text("→ Press P to pause", 26, 60, 465)

        back = animated_button("BACK", 150, 560, 200, 55,
                               LIGHT_BLUE, BLUE, "back")

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if back:
            return

        pygame.display.update()

def start_menu():
    global HIGH_SCORE

    while True:
        clock.tick(30)
        WIN.fill((20, 30, 50))

        draw_text("BALL CATCHER", 55, WIDTH // 2, 150, GOLD, center=True)
        draw_text("Lets's play", 30, WIDTH // 2, 210, WHITE, center=True)

        draw_text(f"High Score: {HIGH_SCORE}", 26, WIDTH // 2, 260, LIGHT_BLUE, center=True)

        start = animated_button("START", 150, 330, 200, 60, GOLD, BLUE, "start")
        inst = animated_button("HOW TO PLAY", 150, 410, 200, 60, LIGHT_BLUE, PURPLE, "inst")
        quit_btn = animated_button("QUIT", 150, 490, 200, 60, RED, BLUE, "quit")

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if start:
            return
        if inst:
            instructions_screen()
        if quit_btn:
            pygame.quit()
            sys.exit()

        pygame.display.update()

def game_over_screen():
    global HIGH_SCORE
    if score > HIGH_SCORE:
        HIGH_SCORE = score
        save_highscore(score)

    while True:
        clock.tick(30)
        WIN.fill((20, 30, 50))

        draw_text("GAME OVER", 60, WIDTH // 2, 240, GOLD, center=True)
        draw_text(f"Your Score: {score}", 35, WIDTH // 2, 320, WHITE, center=True)
        draw_text(f"High Score: {HIGH_SCORE}", 30, WIDTH // 2, 360, LIGHT_BLUE, center=True)

        restart = animated_button("RESTART", 150, 430, 200, 60, GOLD, BLUE, "restart")
        menu = animated_button("MENU", 150, 510, 200, 60, LIGHT_BLUE, BLUE, "menu")

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if restart:
            return "restart"
        if menu:
            return "menu"

        pygame.display.update()
def main_game():
    global score, lives, ball_speed, freeze_active, freeze_end_time, shield_active, balls, sparkles, floating_texts

    bucket_x = WIDTH // 2 - bucket_width // 2
    score = 0
    lives = float(max_lives)
    ball_speed = 4
    freeze_active = False
    shield_active = False
    balls = []
    sparkles = []
    floating_texts = []
    paused = False

    while True:
        clock.tick(FPS)
        now = pygame.time.get_ticks()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_p:
                paused = not paused

        if paused:
            WIN.fill((20, 30, 50))
            draw_text("PAUSED", 55, WIDTH // 2, 300, WHITE, center=True)
            draw_text("Press P to resume", 26, WIDTH // 2, 360, LIGHT_BLUE, center=True)
            pygame.display.update()
            continue

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and bucket_x > 0:
            bucket_x -= bucket_speed
        if keys[pygame.K_RIGHT] and bucket_x < WIDTH - bucket_width:
            bucket_x += bucket_speed

        if random.randint(1, 25) == 1:
            spawn_ball()

        if freeze_active and now > freeze_end_time:
            freeze_active = False

        for ball in balls[:]:
            x, y, size, kind = ball

            fall_speed = ball_speed + 3 if kind == "fast" else ball_speed
            if freeze_active:
                fall_speed *= 0.4

            ball[1] += fall_speed

            # MISSED
            if ball[1] > HEIGHT:
                balls.remove(ball)
                if shield_active:
                    shield_active = False
                    add_floating_text(x, HEIGHT - 80, "Shield broke!", RED)
                else:
                    lives -= life_loss_rate
                if lives <= 0:
                    return "gameover"
                continue

            if HEIGHT - 70 < y + size < HEIGHT - 45 and bucket_x < x < bucket_x + bucket_width:

                if kind == "bonus":
                    score += 5
                    create_sparkle(x, y, GOLD)
                    add_floating_text(x, y - 10, "+5", GOLD)

                elif kind == "heart":
                    lives = min(max_lives, lives + 1)
                    create_heart_particles(x, y)
                    add_floating_text(x, y - 10, "+1 Life", PINK)

                elif kind == "freeze":
                    freeze_active = True
                    freeze_end_time = now + 5000
                    create_sparkle(x, y, CYAN)
                    add_floating_text(x, y - 10, "Freeze!", CYAN)

                elif kind == "shield":
                    shield_active = True
                    create_sparkle(x, y, PURPLE)
                    add_floating_text(x, y - 10, "Shield!", PURPLE)

                else:  
                    score += 1
                    create_sparkle(x, y, WHITE)
                    add_floating_text(x, y - 10, "+1", WHITE)

                balls.remove(ball)

                if kind in ["normal", "fast", "bonus"]:
                    ball_speed += 0.05

        lives = max(0, min(lives, max_lives))

        draw_gradient_background()
        draw_bucket(bucket_x)
        draw_balls()
        draw_sparkles()
        draw_floating_texts()
        draw_hud()

        pygame.display.update()

def main():
    while True:
        start_menu()
        result = main_game()

        if result == "gameover":
            action = game_over_screen()
            if action == "restart":
                continue
            if action == "menu":
                continue

main()
