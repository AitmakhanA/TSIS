import pygame
import random
import time
import json
from db import *

pygame.init()

WIDTH, HEIGHT = 600, 400
CELL = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake + Working Settings")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
RED = (200, 0, 0)
BLACK = (0, 0, 0)

font = pygame.font.SysFont("Arial", 20)


# ───────────────── SETTINGS ─────────────────
def load_settings():
    try:
        with open("settings.json", "r") as f:
            return json.load(f)
    except:
        return {
            "snake_color": [0, 200, 0],
            "grid": True,
            "sound": True
        }


def save_settings(settings):
    with open("settings.json", "w") as f:
        json.dump(settings, f)


settings = load_settings()
SNAKE_COLOR = tuple(settings["snake_color"])
GRID = settings["grid"]
SOUND = settings["sound"]


# ───────────────── USERNAME ─────────────────
def input_username():
    username = ""

    while True:
        screen.fill(BLACK)
        text = font.render("Enter name: " + username, True, WHITE)
        screen.blit(text, (100, 180))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return username
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                else:
                    username += event.unicode


# ───────────────── FOOD ─────────────────
def generate_food(snake):
    while True:
        pos = (
            random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL)
        )
        if pos not in snake:
            return pos


# ───────────────── GAME ─────────────────
def run_game(player_id):
    global SNAKE_COLOR, GRID, SOUND

    snake = [(100, 100), (80, 100), (60, 100)]
    direction = (CELL, 0)

    food = generate_food(snake)

    score = 0
    level = 1
    speed = 7

    best_score = get_best_score(player_id)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    direction = (0, -CELL)
                elif event.key == pygame.K_DOWN:
                    direction = (0, CELL)
                elif event.key == pygame.K_LEFT:
                    direction = (-CELL, 0)
                elif event.key == pygame.K_RIGHT:
                    direction = (CELL, 0)

        # move
        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        if head in snake or head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            break

        snake.insert(0, head)

        ate = False

        if head == food:
            score += 1
            food = generate_food(snake)
            ate = True

            if SOUND:
                pass  # сюда можно звук еды

            if score % 5 == 0:
                level += 1
                speed += 1

        if not ate:
            snake.pop()

        # ───────────────── DRAW ─────────────────
        screen.fill(BLACK)

        # GRID (REAL TOGGLE)
        if GRID:
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, CELL):
                pygame.draw.line(screen, (40, 40, 40), (0, y), (WIDTH, y))

        # snake (COLOR WORKS)
        for s in snake:
            pygame.draw.rect(screen, SNAKE_COLOR, (*s, CELL, CELL))

        pygame.draw.rect(screen, RED, (*food, CELL, CELL))

        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Level: {level}", True, WHITE), (10, 30))
        screen.blit(font.render(f"Best: {best_score}", True, WHITE), (10, 50))

        pygame.display.update()
        clock.tick(speed)

    save_game(player_id, score, level)
    return score


# ───────────────── GAME OVER ─────────────────
def game_over_screen(score, best):
    while True:
        screen.fill(BLACK)

        screen.blit(font.render("GAME OVER", True, WHITE), (230, 120))
        screen.blit(font.render(f"Score: {score}", True, WHITE), (230, 160))
        screen.blit(font.render(f"Best: {best}", True, WHITE), (230, 190))
        screen.blit(font.render("ENTER - back", True, WHITE), (220, 240))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return


# ───────────────── MENU ─────────────────
def main_menu():
    while True:
        screen.fill(BLACK)

        screen.blit(font.render("1 PLAY", True, WHITE), (250, 150))
        screen.blit(font.render("2 LEADERBOARD", True, WHITE), (220, 180))
        screen.blit(font.render("3 SETTINGS", True, WHITE), (240, 210))
        screen.blit(font.render("ESC EXIT", True, WHITE), (250, 240))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return "play"
                if event.key == pygame.K_2:
                    return "leaderboard"
                if event.key == pygame.K_3:
                    return "settings"
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()


# ───────────────── SETTINGS SCREEN ─────────────────
def settings_screen():
    global settings, SNAKE_COLOR, GRID, SOUND

    while True:
        screen.fill(BLACK)

        screen.blit(font.render("G - Grid ON/OFF", True, WHITE), (200, 140))
        screen.blit(font.render("S - Sound ON/OFF", True, WHITE), (200, 170))
        screen.blit(font.render("C - Random Color", True, WHITE), (200, 200))
        screen.blit(font.render("ENTER - Save & Back", True, WHITE), (200, 240))

        pygame.draw.rect(screen, SNAKE_COLOR, (200, 280, 40, 40))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_g:
                    GRID = not GRID

                if event.key == pygame.K_s:
                    SOUND = not SOUND

                if event.key == pygame.K_c:
                    SNAKE_COLOR = (
                        random.randint(0, 255),
                        random.randint(0, 255),
                        random.randint(0, 255)
                    )

                if event.key == pygame.K_RETURN:
                    settings["grid"] = GRID
                    settings["sound"] = SOUND
                    settings["snake_color"] = list(SNAKE_COLOR)

                    save_settings(settings)
                    return


# ───────────────── LEADERBOARD ─────────────────
def show_leaderboard():
    data = get_top_scores()

    while True:
        screen.fill(BLACK)

        screen.blit(font.render("TOP 10", True, WHITE), (250, 50))

        y = 120
        for i, (name, score) in enumerate(data):
            screen.blit(font.render(f"{i+1}. {name} - {score}", True, WHITE), (200, y))
            y += 30

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                return


# ───────────────── MAIN ─────────────────
def main():
    username = input_username()
    player_id = get_or_create_player(username)

    while True:
        action = main_menu()

        if action == "play":
            score = run_game(player_id)
            best = get_best_score(player_id)
            game_over_screen(score, best)

        elif action == "leaderboard":
            show_leaderboard()

        elif action == "settings":
            settings_screen()


if __name__ == "__main__":
    main()
