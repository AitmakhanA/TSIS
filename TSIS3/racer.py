import pygame
import random
import sys
import json

pygame.init()

# ── SCREEN ─────────────────────────────
SCREEN_W, SCREEN_H = 400, 600
FPS = 60
ROAD_LEFT = 60
ROAD_RIGHT = 340
LANE_W = (ROAD_RIGHT - ROAD_LEFT) // 3

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (70, 70, 70)
RED = (200, 0, 0)
BLUE = (0, 150, 255)
GREEN = (0, 200, 0)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)
large_font = pygame.font.SysFont("Arial", 40, bold=True)

# ── GLOBAL SETTINGS ─────────────────────
game_settings = {
    "car_color": BLUE,
    "difficulty": "Normal",
    "name": "Player1"
}

# ── IMAGES ─────────────────────────────
try:
    player_img = pygame.transform.scale(pygame.image.load("xd/Player.png").convert_alpha(), (30, 50))
    enemy_img = pygame.transform.scale(pygame.image.load("xd/Enemy.png").convert_alpha(), (30, 50))
except:
    player_img = pygame.Surface((30, 50)); player_img.fill(BLUE)
    enemy_img = pygame.Surface((30, 50)); enemy_img.fill(RED)

# ── КЛАСС КНОПКИ ДЛЯ МЕНЮ ───────────────
class Button:
    def __init__(self, text, x, y, w, h, color, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.callback = callback
    def draw(self, s):
        pygame.draw.rect(s, self.color, self.rect, border_radius=10)
        txt = font.render(self.text, True, WHITE)
        s.blit(txt, (self.rect.centerx - txt.get_width()//2, self.rect.centery - txt.get_height()//2))
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos): return self.callback()
        return None

# ── ВСЕ ТВОИ ОРИГИНАЛЬНЫЕ КЛАССЫ (БЕЗ ИЗМЕНЕНИЙ ЛОГИКИ) ──
def lane_x(lane, w):
    return ROAD_LEFT + lane * LANE_W + (LANE_W - w) // 2

def save_score(name, score, distance):
    try:
        with open("leaderboard.json", "r") as f: data = json.load(f)
    except: data = []
    data.append({"name": name, "score": score, "distance": distance})
    data = sorted(data, key=lambda x: x["score"], reverse=True)[:10]
    with open("leaderboard.json", "w") as f: json.dump(data, f)

class Road:
    def __init__(self):
        self.offset = 0
        self.speed = 5
    def update(self):
        self.offset = (self.offset + self.speed) % 40
    def draw(self, s):
        s.fill((20, 20, 20))
        pygame.draw.rect(s, GRAY, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, SCREEN_H))
        for i in range(1, 3):
            x = ROAD_LEFT + i * LANE_W
            for y in range(-40, SCREEN_H, 40):
                pygame.draw.rect(s, WHITE, (x - 2, y + self.offset, 4, 20))

class Player:
    def __init__(self):
        self.w, self.h = 30, 50
        self.x = SCREEN_W // 2 - self.w // 2
        self.y = SCREEN_H - 100
        self.spd = 5
        self.power = None
        self.power_timer = 0
        self.shield = False
        self.slow = 0
    def move(self, keys):
        speed = self.spd
        if self.power == "nitro": speed += 3
        if self.slow > 0: speed -= 2
        if keys[pygame.K_LEFT] and self.x > ROAD_LEFT: self.x -= speed
        elif keys[pygame.K_RIGHT] and self.x + self.w < ROAD_RIGHT: self.x += speed
    def update(self):
        if self.power_timer > 0: self.power_timer -= 1
        else: self.power = None
        if self.slow > 0: self.slow -= 1
    def draw(self, s):
        s.blit(player_img, (self.x, self.y))
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

class Enemy:
    def __init__(self, speed):
        self.w, self.h = 30, 50
        self.lane = random.randint(0, 2)
        self.x = lane_x(self.lane, self.w)
        self.y = -50
        self.spd = speed
    def update(self): self.y += self.spd
    def draw(self, s): s.blit(enemy_img, (self.x, self.y))
    def rect(self): return pygame.Rect(self.x, self.y, self.w, self.h)

class Obstacle:
    def __init__(self):
        self.lane = random.randint(0, 2)
        self.x = lane_x(self.lane, 30)
        self.y = random.randint(-300, -80)
        self.type = random.choice(["barrier", "oil", "pothole"])
        self.spd = 4
    def update(self): self.y += self.spd
    def draw(self, s):
        color = RED if self.type == "barrier" else ORANGE if self.type == "oil" else BLUE
        pygame.draw.rect(s, color, (self.x, self.y, 30, 30))
    def rect(self): return pygame.Rect(self.x, self.y, 30, 30)

class RoadEvent:
    def __init__(self):
        self.lane = random.randint(0, 2)
        self.x = lane_x(self.lane, 30)
        self.y = random.randint(-300, -80)
        self.type = random.choice(["nitro", "bump"])
        self.spd = 4
    def update(self): self.y += self.spd
    def draw(self, s):
        color = GREEN if self.type == "nitro" else YELLOW
        pygame.draw.rect(s, color, (self.x, self.y, 30, 30))
    def rect(self): return pygame.Rect(self.x, self.y, 30, 30)

class Coin:
    def __init__(self, speed):
        self.x = random.randint(ROAD_LEFT + 10, ROAD_RIGHT - 10)
        self.y = -10
        self.spd = speed
        r = random.random()
        if r < 0.1: self.value, self.color = 3, (255, 215, 0)
        elif r < 0.4: self.value, self.color = 2, (192, 192, 192)
        else: self.value, self.color = 1, (205, 127, 50)
    def update(self): self.y += self.spd
    def draw(self, s): pygame.draw.circle(s, self.color, (self.x, self.y), 8)
    def rect(self): return pygame.Rect(self.x - 8, self.y - 8, 16, 16)

class PowerUp:
    def __init__(self):
        self.lane = random.randint(0, 2)
        self.x = lane_x(self.lane, 20)
        self.y = random.randint(-300, -80)
        self.type = random.choice(["nitro", "shield", "repair"])
        self.spd = 4
        self.life = 300
    def update(self):
        self.y += self.spd
        self.life -= 1
    def draw(self, s):
        color = GREEN if self.type == "nitro" else (0, 180, 255) if self.type == "shield" else (255, 100, 100)
        pygame.draw.rect(s, color, (self.x, self.y, 20, 20))
    def rect(self): return pygame.Rect(self.x, self.y, 20, 20)

def draw_hud(s, score, coins, distance, player):
    s.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
    s.blit(font.render(f"Coins: {coins}", True, YELLOW), (250, 10))
    s.blit(font.render(f"Distance: {distance}", True, WHITE), (10, 40))
    if player.power:
        s.blit(font.render(f"POWER: {player.power}", True, WHITE), (10, 70))
        s.blit(font.render(f"TIME: {player.power_timer//60}", True, WHITE), (10, 90))

# ── ЭКРАНЫ МЕНЮ ────────────────────────

def main_menu():
    buttons = [
        Button("PLAY", 100, 200, 200, 50, GREEN, lambda: "GAME"),
        Button("LEADERBOARD", 100, 270, 200, 50, BLUE, lambda: "LEADERBOARD"),
        Button("SETTINGS", 100, 340, 200, 50, GRAY, lambda: "SETTINGS"),
        Button("QUIT", 100, 410, 200, 50, RED, lambda: "QUIT")
    ]
    while True:
        screen.fill(BLACK)
        title = large_font.render("RACER PRO", True, WHITE)
        screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 80))
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            for b in buttons:
                res = b.handle_event(event)
                if res: return res
        for b in buttons: b.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

def settings_screen():
    def change_diff():
        diffs = ["Normal", "Hard", "Pro"]
        game_settings["difficulty"] = diffs[(diffs.index(game_settings["difficulty"]) + 1) % 3]
    while True:
        screen.fill(BLACK)
        btns = [
            Button(f"Difficulty: {game_settings['difficulty']}", 100, 250, 200, 50, GRAY, change_diff),
            Button("BACK", 100, 350, 200, 50, RED, lambda: "MENU")
        ]
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            for b in btns:
                res = b.handle_event(event)
                if res: return res
        for b in btns: b.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

def leaderboard_view():
    while True:
        screen.fill(BLACK)
        try:
            with open("leaderboard.json", "r") as f: data = json.load(f)
        except: data = []
        y = 100
        for i, item in enumerate(data[:10]):
            txt = font.render(f"{i+1}. {item['name']} - {item['score']}", True, WHITE)
            screen.blit(txt, (50, y)); y += 30
        btn = Button("BACK", 100, 500, 200, 40, RED, lambda: "MENU")
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if btn.handle_event(event): return "MENU"
        btn.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

def game_over_screen(score, dist, coins):
    save_score(game_settings["name"], score, dist)
    while True:
        screen.fill((50, 0, 0))
        txt = large_font.render("GAME OVER", True, RED)
        screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, 150))
        res = font.render(f"Score: {score}  Dist: {dist}", True, WHITE)
        screen.blit(res, (SCREEN_W//2 - res.get_width()//2, 220))
        btns = [
            Button("RETRY", 50, 400, 140, 50, GREEN, lambda: "GAME"),
            Button("MENU", 210, 400, 140, 50, BLUE, lambda: "MENU")
        ]
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            for b in btns:
                r = b.handle_event(event)
                if r: return r
        for b in btns: b.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

# ──MAIN──
def run_game():
    road = Road()
    player = Player()
    enemies, obstacles, events, coins, powers = [], [], [], [], []
    score, coin_count, distance, game_over = 0, 0, 0, False
    enemy_timer, obstacle_timer, event_timer, coin_timer, power_timer = 0, 0, 0, 0, 0

    while True:
        clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "QUIT"

        keys = pygame.key.get_pressed()
        if not game_over:
            player.move(keys)
            player.update()
            road.update()
            distance += 1
            speed = 4 + score // 5
            road.speed = speed

            enemy_timer += 1
            obstacle_timer += 1
            event_timer += 1
            coin_timer += 1
            power_timer += 1

            if enemy_timer > 50: enemies.append(Enemy(speed)); enemy_timer = 0
            if obstacle_timer > 90: obstacles.append(Obstacle()); obstacle_timer = 0
            if event_timer > 160: events.append(RoadEvent()); event_timer = 0
            if coin_timer > 100: coins.append(Coin(speed)); coin_timer = 0
            if power_timer > 220: powers.append(PowerUp()); power_timer = 0

            for e in enemies[:]:
                e.update()
                if e.y > SCREEN_H: enemies.remove(e); score += 1
                elif e.rect().colliderect(player.rect()):
                    if player.shield: player.shield = False; enemies.remove(e)
                    else: game_over = True

            for o in obstacles[:]:
                o.update()
                if o.y > SCREEN_H: obstacles.remove(o)
                elif o.rect().colliderect(player.rect()):
                    if o.type == "barrier": game_over = True
                    elif o.type == "oil": player.slow = 120
                    elif o.type == "pothole": player.slow = 180

            for ev in events[:]:
                ev.update()
                if ev.y > SCREEN_H: events.remove(ev)
                elif ev.rect().colliderect(player.rect()):
                    if ev.type == "nitro": player.power = "nitro"; player.power_timer = 240
                    elif ev.type == "bump": player.slow = 90

            for c in coins[:]:
                c.update()
                if c.y > SCREEN_H: coins.remove(c)
                elif c.rect().colliderect(player.rect()): coins.remove(c); coin_count += c.value

            for p in powers[:]:
                p.update()
                if p.life <= 0: powers.remove(p)
                elif p.rect().colliderect(player.rect()):
                    powers.remove(p); player.power = p.type; player.power_timer = 240
                    if p.type == "repair":
                        if enemies: enemies.pop(0)
                        elif obstacles: obstacles.pop(0)
                    if p.type == "shield": player.shield = True

        road.draw(screen)
        for e in enemies: e.draw(screen)
        for o in obstacles: o.draw(screen)
        for ev in events: ev.draw(screen)
        for c in coins: c.draw(screen)
        for p in powers: p.draw(screen)
        player.draw(screen)
        draw_hud(screen, score, coin_count, distance, player)

        if game_over:
            return game_over_screen(coin_count * 2 + score + distance // 10, distance, coin_count)

        pygame.display.flip()

# ── ТОЧКА ВХОДА ────────────────────────
def main():
    state = "MENU"
    while state != "QUIT":
        if state == "MENU": state = main_menu()
        elif state == "GAME": state = run_game()
        elif state == "SETTINGS": state = settings_screen()
        elif state == "LEADERBOARD": state = leaderboard_view()
    pygame.quit()

if __name__ == "__main__":
    main() 
