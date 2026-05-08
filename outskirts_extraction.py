import pygame
import sys
import random
import math

pygame.init()
WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Outskirts Extraction - Free Fire VFX Edition")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28, bold=True)
big_font = pygame.font.SysFont("Arial", 56, bold=True)

# ============== ADVANCED PARTICLE SYSTEM (Free Fire Style) ==============
class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=6, gravity=0.2):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = color
        self.life = self.max_life = life
        self.size = size
        self.gravity = gravity
        self.alpha = 255

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life -= 1
        self.alpha = int(255 * (self.life / self.max_life))
        self.size = max(1, int(self.life / self.max_life * self.size))

    def draw(self):
        if self.life <= 0: return
        s = pygame.Surface((self.size*3, self.size*3), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, self.alpha), (self.size*1.5, self.size*1.5), self.size)
        screen.blit(s, (self.x - self.size*1.5, self.y - self.size*1.5))

particles = []

def freefire_explosion(x, y, intensity=1):
    """Big flashy Free Fire style explosion"""
    colors = [(255, 200, 0), (255, 80, 0), (200, 0, 0), (255, 255, 150)]
    for _ in range(45 * intensity):
        vx = random.uniform(-7, 7)
        vy = random.uniform(-9, 2)
        life = random.randint(25, 55)
        particles.append(Particle(x, y, vx, vy, random.choice(colors), life, random.randint(6,12), 0.25))
    
    # Smoke
    for _ in range(25):
        particles.append(Particle(x, y, random.uniform(-3,3), random.uniform(-5,1), (80,80,80), 60, 14, 0.1))
    
    # Sparks
    for _ in range(20):
        particles.append(Particle(x, y, random.uniform(-12,12), random.uniform(-12,3), (255,240,100), 18, 4, 0.4))

def muzzle_flash_vfx(x, y, angle):
    for _ in range(12):
        particles.append(Particle(x, y, 
                                math.cos(math.radians(angle)) * random.uniform(8,15),
                                math.sin(math.radians(angle)) * random.uniform(8,15),
                                (255, 240, 100), 8, 7))

def hit_sparks(x, y):
    for _ in range(15):
        particles.append(Particle(x, y, random.uniform(-10,10), random.uniform(-10,5), (255,220,80), 12, 5))

# Game Variables
player_pos = [130, HEIGHT//2]
player_health = 100
player_score = 0
animation_frame = 0
screen_shake = 0

target_pos = [WIDTH - 160, HEIGHT//2]
target_rescued = False
target_escorted = False

in_vehicle = False
vehicle_type = "bike"

enemies = []
bullets = []
game_over = False
win = False

def generate_random_map():
    global obstacles
    obstacles = []
    for _ in range(14):
        obstacles.append(pygame.Rect(random.randint(100, WIDTH-200), random.randint(60, HEIGHT-180),
                                    random.randint(80, 190), random.randint(90, 170)))

generate_random_map()

def draw_map():
    screen.fill((18, 55, 18))
    pygame.draw.rect(screen, (35, 35, 40), (0, 130, WIDTH, HEIGHT-260))  # Road
    for rect in obstacles:
        pygame.draw.rect(screen, (65, 65, 70), rect)
        pygame.draw.rect(screen, (110, 110, 115), rect, 5)

running = True
while running:
    clock.tick(60)
    animation_frame += 1
    draw_map()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (win or game_over):
            # Reset
            player_pos = [130, HEIGHT//2]
            target_pos = [WIDTH - 160, HEIGHT//2]
            player_health = 100
            target_rescued = target_escorted = win = game_over = False
            bullets.clear()
            particles.clear()
            enemies.clear()
            for _ in range(12):
                enemies.append({"pos": [random.randint(450, WIDTH-220), random.randint(120, HEIGHT-160)],
                              "health": 70, "speed": random.uniform(3.0, 4.0)})
            generate_random_map()

    # Movement
    keys = pygame.key.get_pressed()
    speed = 9 if in_vehicle else 5.8
    if keys[pygame.K_w] or keys[pygame.K_UP]:    player_pos[1] -= speed
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:  player_pos[1] += speed
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:  player_pos[0] -= speed
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: player_pos[0] += speed

    player_pos[0] = max(40, min(WIDTH-40, player_pos[0]))
    player_pos[1] = max(40, min(HEIGHT-40, player_pos[1]))

    # Vehicle Toggle (V key)
    if keys[pygame.K_v] and not target_rescued and math.hypot(player_pos[0]-target_pos[0], player_pos[1]-target_pos[1]) < 100:
        in_vehicle = not in_vehicle
        vehicle_type = "car" if vehicle_type == "bike" else "bike"

    # Shooting - Free Fire Style
    if pygame.mouse.get_pressed()[0] and animation_frame % 4 == 0:
        mx, my = pygame.mouse.get_pos()
        dx = mx - player_pos[0]
        dy = my - player_pos[1]
        dist = math.hypot(dx, dy) or 1
        bullets.append({"pos": [player_pos[0], player_pos[1]], "dir": (dx/dist, dy/dist)})
        muzzle_flash_vfx(player_pos[0] + dx/dist*22, player_pos[1] + dy/dist*22, math.degrees(math.atan2(dy, dx)))

    # Update Bullets + VFX
    for b in bullets[:]:
        b["pos"][0] += b["dir"][0] * 16
        b["pos"][1] += b["dir"][1] * 16
        # Glowing bullet
        pygame.draw.circle(screen, (255, 240, 80), (int(b["pos"][0]), int(b["pos"][1])), 9)
        pygame.draw.circle(screen, (255, 255, 255), (int(b["pos"][0]), int(b["pos"][1])), 4)
        if not (0 < b["pos"][0] < WIDTH and 0 < b["pos"][1] < HEIGHT):
            bullets.remove(b)

    # Enemies
    for enemy in enemies[:]:
        tx = player_pos[0] if not target_rescued else target_pos[0]
        ty = player_pos[1] if not target_rescued else target_pos[1]
        dx = tx - enemy["pos"][0]
        dy = ty - enemy["pos"][1]
        d = math.hypot(dx, dy) or 1
        enemy["pos"][0] += (dx/d) * enemy["speed"]
        enemy["pos"][1] += (dy/d) * enemy["speed"]

        # Hit detection
        for b in bullets[:]:
            if math.hypot(b["pos"][0]-enemy["pos"][0], b["pos"][1]-enemy["pos"][1]) < 28:
                enemy["health"] -= 45
                hit_sparks(b["pos"][0], b["pos"][1])
                bullets.remove(b)
                if enemy["health"] <= 0:
                    freefire_explosion(enemy["pos"][0], enemy["pos"][1], 2)
                    enemies.remove(enemy)
                    player_score += 150
                break

        if math.hypot(player_pos[0]-enemy["pos"][0], player_pos[1]-enemy["pos"][1]) < 30:
            player_health -= 1.5
            screen_shake = 7

    # Rescue & Escort
    if not target_rescued and math.hypot(player_pos[0]-target_pos[0], player_pos[1]-target_pos[1]) < 50:
        target_rescued = True
        freefire_explosion(target_pos[0], target_pos[1])

    if target_rescued and not target_escorted:
        if math.hypot(player_pos[0]-target_pos[0], player_pos[1]-target_pos[1]) < 80:
            target_pos[0] = player_pos[0] + 50
            target_pos[1] = player_pos[1]
        if target_pos[0] > WIDTH - 80:
            target_escorted = True
            win = True
            freefire_explosion(target_pos[0], target_pos[1], 3)

    # Draw Player & Lena (Free Fire Style)
    color = (255, 215, 0) if in_vehicle else (0, 110, 255)
    pygame.draw.circle(screen, color, (int(player_pos[0]), int(player_pos[1])), 20)
    pygame.draw.circle(screen, (230, 180, 140), (int(player_pos[0]), int(player_pos[1])-10), 11)  # Head

    # Lena
    lcolor = (0, 255, 100) if target_rescued else (255, 200, 0)
    sway = math.sin(animation_frame*0.25)*5
    pygame.draw.circle(screen, lcolor, (int(target_pos[0]+sway), int(target_pos[1])), 19)

    # Draw Enemies
    for e in enemies:
        pygame.draw.circle(screen, (180, 20, 20), (int(e["pos"][0]), int(e["pos"][1])), 19)

    # Update & Draw Particles
    for p in particles[:]:
        p.update()
        p.draw()
        if p.life <= 0:
            particles.remove(p)

    # HUD
    screen.blit(font.render(f"HP {int(player_health)}", True, (255, 60, 60)), (30, 20))
    screen.blit(font.render(f"SCORE {player_score}", True, (255, 255, 80)), (30, 60))
    if target_rescued and not target_escorted:
        txt = font.render("ESCORT LENA → SAFE ZONE", True, (0, 255, 120))
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 25))

    # Screen Shake
    if screen_shake > 0:
        shake = random.randint(-screen_shake, screen_shake)
        screen.blit(screen, (shake, shake))
        screen_shake -= 1

    if win:
        pygame.draw.rect(screen, (0,0,0,220), (0,0,WIDTH,HEIGHT))
        screen.blit(big_font.render("VICTORY ROYALE!", True, (0, 255, 100)), (WIDTH//2 - 260, HEIGHT//2 - 80))
    if player_health <= 0:
        game_over = True
        pygame.draw.rect(screen, (0,0,0,220), (0,0,WIDTH,HEIGHT))
        screen.blit(big_font.render("ELIMINATED", True, (200, 0, 0)), (WIDTH//2 - 200, HEIGHT//2 - 80))

    pygame.display.flip()

pygame.quit()
sys.exit()