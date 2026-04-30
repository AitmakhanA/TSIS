import pygame
import math
import datetime

pygame.init()

SCREEN_W, SCREEN_H = 1100, 700
TOOLBAR_H = 100

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Paint UI Version Pro")
clock = pygame.time.Clock()

canvas = pygame.Surface((SCREEN_W, SCREEN_H - TOOLBAR_H))
canvas.fill((255, 255, 255))

font = pygame.font.SysFont("Arial", 14)
text_font = pygame.font.SysFont("Arial", 24)

# ── STATE ─────────────────────────────
tool = "brush"
color = (0, 0, 0)
radius = 5
drawing = False
start_pos = None
last_pos = None


typing = False
text_content = ""
text_pos = None

# ── BUTTONS ───────────────────────────
buttons = {
    "brush": pygame.Rect(10, 10, 60, 30),
    "line": pygame.Rect(80, 10, 60, 30),
    "rect": pygame.Rect(150, 10, 50, 30),
    "circle": pygame.Rect(210, 10, 60, 30),
    "square": pygame.Rect(280, 10, 60, 30),
    "right tri": pygame.Rect(350, 10, 70, 30),
    "eq tri": pygame.Rect(430, 10, 60, 30),
    "rhombus": pygame.Rect(500, 10, 70, 30),
    "fill": pygame.Rect(580, 10, 60, 30),
    "text": pygame.Rect(650, 10, 60, 30),
    "clear": pygame.Rect(720, 10, 60, 30),
    # Размеры
    "size 2": pygame.Rect(10, 50, 60, 30),
    "size 5": pygame.Rect(80, 50, 60, 30),
    "size 10": pygame.Rect(150, 50, 60, 30),
    # Цвета
    "black": pygame.Rect(220, 50, 30, 30),
    "red": pygame.Rect(260, 50, 30, 30),
    "green": pygame.Rect(300, 50, 30, 30),
    "blue": pygame.Rect(340, 50, 30, 30),
}


# ── FUNCTIONS ─────────────────────────
def flood_fill(surface, x, y, new_color):
    target_color = surface.get_at((x, y))
    if target_color == new_color: return

    pixels = [(x, y)]
    width, height = surface.get_size()

    while pixels:
        curr_x, curr_y = pixels.pop()
        if curr_x < 0 or curr_x >= width or curr_y < 0 or curr_y >= height:
            continue
        if surface.get_at((curr_x, curr_y)) != target_color:
            continue

        surface.set_at((curr_x, curr_y), new_color)
        pixels.append((curr_x + 1, curr_y))
        pixels.append((curr_x - 1, curr_y))
        pixels.append((curr_x, curr_y + 1))
        pixels.append((curr_x, curr_y - 1))


def draw_line_tool(surface, color, start, end, width):
    pygame.draw.line(surface, color, start, end, width)


def get_pts(name, s, e):
    x1, y1 = s
    x2, y2 = e
    w, h = x2 - x1, y2 - y1
    if name == "square":
        side = max(abs(w), abs(h))
        sw = side if w > 0 else -side
        sh = side if h > 0 else -side
        return [(x1, y1), (x1 + sw, y1), (x1 + sw, y1 + sh), (x1, y1 + sh)]
    if name == "right tri": return [(x1, y1), (x1, y2), (x2, y2)]
    if name == "eq tri": return [(x1 + w // 2, y1), (x2, y2), (x1, y2)]
    if name == "rhombus": return [(x1 + w // 2, y1), (x2, y1 + h // 2), (x1 + w // 2, y2), (x1, y1 + h // 2)]
    return []


def draw_button(name, rect, active=False):
    color_btn = (100, 100, 100) if active else (200, 200, 200)
    if name in ["black", "red", "green", "blue"]:
        color_btn = (0, 0, 0) if name == "black" else (255, 0, 0) if name == "red" else (
        0, 255, 0) if name == "green" else (0, 0, 255)
    pygame.draw.rect(screen, color_btn, rect)
    pygame.draw.rect(screen, (0, 0, 0), rect, 1)
    text_surface = font.render(name, True,
                               (0, 0, 0) if not active and name not in ["black", "blue"] else (255, 255, 255))
    screen.blit(text_surface, (rect.x + 5, rect.y + 5))


# ── MAIN LOOP ─────────────────────────
while True:
    mx, my = pygame.mouse.get_pos()
    cur = (mx, my - TOOLBAR_H)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1: radius = 2
            if event.key == pygame.K_2: radius = 5
            if event.key == pygame.K_3: radius = 10

            if event.key == pygame.K_s and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                pygame.image.save(canvas, f"canvas_{timestamp}.png")
                print(f"Saved: canvas_{timestamp}.png")

            if typing:
                if event.key == pygame.K_RETURN:
                    rendered_text = text_font.render(text_content, True, color)
                    canvas.blit(rendered_text, text_pos)
                    typing = False
                    text_content = ""
                elif event.key == pygame.K_ESCAPE:
                    typing = False
                    text_content = ""
                elif event.key == pygame.K_BACKSPACE:
                    text_content = text_content[:-1]
                else:
                    text_content += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN:
            if my < TOOLBAR_H:
                for name, rect in buttons.items():
                    if rect.collidepoint(mx, my):
                        if name == "clear":
                            canvas.fill((255, 255, 255))
                        elif name == "size 2":
                            radius = 2
                        elif name == "size 5":
                            radius = 5
                        elif name == "size 10":
                            radius = 10
                        elif name in ["black", "red", "green", "blue"]:
                            color = (0, 0, 0) if name == "black" else (255, 0, 0) if name == "red" else (
                            0, 255, 0) if name == "green" else (0, 0, 255)
                        else:
                            tool = name
            else:
                if tool == "fill":
                    flood_fill(canvas, cur[0], cur[1], color)
                elif tool == "text":
                    typing = True
                    text_pos = cur
                    text_content = ""
                else:
                    drawing = True
                    start_pos = cur
                    last_pos = cur

        if event.type == pygame.MOUSEBUTTONUP:
            if drawing:
                if tool in ["square", "right tri", "eq tri", "rhombus"]:
                    pts = get_pts(tool, start_pos, cur)
                    pygame.draw.polygon(canvas, color, pts, radius)
                elif tool == "rect":
                    r = pygame.Rect(start_pos, (cur[0] - start_pos[0], cur[1] - start_pos[1]))
                    r.normalize()
                    pygame.draw.rect(canvas, color, r, radius)
                elif tool == "circle":
                    d = int(math.hypot(cur[0] - start_pos[0], cur[1] - start_pos[1]))
                    pygame.draw.circle(canvas, color, start_pos, d, radius)
                elif tool == "line":
                    draw_line_tool(canvas, color, start_pos, cur, radius)
                drawing = False

    if drawing and my >= TOOLBAR_H:
        if tool == "brush":
            # Pencil tool: draw continuously using line between consecutive positions
            pygame.draw.line(canvas, color, last_pos, cur, radius)
            last_pos = cur
        elif tool == "eraser":
            pygame.draw.line(canvas, (255, 255, 255), last_pos, cur, radius * 2)
            last_pos = cur


    screen.fill((220, 220, 220))
    screen.blit(canvas, (0, TOOLBAR_H))

    if drawing and my >= TOOLBAR_H:
        if tool in ["square", "right tri", "eq tri", "rhombus"]:
            pts = [(p[0], p[1] + TOOLBAR_H) for p in get_pts(tool, start_pos, cur)]
            pygame.draw.polygon(screen, color, pts, radius)
        elif tool == "rect":
            pygame.draw.rect(screen, color,
                             (start_pos[0], start_pos[1] + TOOLBAR_H, mx - start_pos[0], my - TOOLBAR_H - start_pos[1]),
                             radius)
        elif tool == "circle":
            d = int(math.hypot(cur[0] - start_pos[0], cur[1] - start_pos[1]))
            pygame.draw.circle(screen, color, (start_pos[0], start_pos[1] + TOOLBAR_H), d, radius)
        elif tool == "line":
            pygame.draw.line(screen, color, (start_pos[0], start_pos[1] + TOOLBAR_H), (mx, my), radius)

    if typing:
        preview_text = text_font.render(text_content + "|", True, color)
        screen.blit(preview_text, (text_pos[0], text_pos[1] + TOOLBAR_H))

    pygame.draw.rect(screen, (180, 180, 180), (0, 0, SCREEN_W, TOOLBAR_H))
    for name, rect in buttons.items():
        is_size_active = (name == f"size {radius}")
        draw_button(name, rect, (tool == name) or is_size_active)

    pygame.display.flip()
    clock.tick(60)
