import pygame, random, sys
from Settings import *

clock = pygame.time.Clock()

# ===== КЛАС ГРАВЕЦЬ =====
class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)  # прямокутник гравця
        self.vel_y = 0  # вертикальна швидкість

    def update(self):
        self.vel_y += GRAVITY  # дія гравітації
        self.rect.y += int(self.vel_y)  # рух гравця по вертикалі

    def jump(self):
        self.vel_y = JUMP_VELOCITY  # стрибок гравця

# ===== КЛАС ПЛАТФОРМА =====
class Platform:
    def __init__(self, x, y, width=100, height=20, moving=False, speed=0):
        self.rect = pygame.Rect(x, y, width, height)  # прямокутник платформи
        self.moving = moving  # чи рухається платформа
        self.speed = speed
        self.dir = 1 if random.random() < 0.5 else -1  # напрям руху
        self.min_x = 0
        self.max_x = 0

    def update(self):
        if self.moving:
            self.rect.x += int(self.speed * self.dir)  # рух платформи
            if self.rect.x < self.min_x or self.rect.x > self.max_x:
                self.dir *= -1
                self.rect.x = max(self.min_x, min(self.rect.x, self.max_x))

# ===== КЛАС ФЛАГ (ЦІЛЬ) =====
class Flag:
    def __init__(self, x, y, width=50, height=10):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, screen):
        pygame.draw.rect(screen, YELLOW, self.rect)  # малюємо флаг

# ===== ФУНКЦІЯ ГЕНЕРАЦІЇ ПЛАТФОРМ =====
def generate_platforms(screen_width, screen_height, level_index):
    platforms = []
    platform_width = max(80, screen_width // 5)
    platform_height = max(16, screen_height // 40)

    step_min = max(80, 100 + level_index*10)  # мінімальна відстань між платформами
    step_max = max(140, 160 + level_index*10) # максимальна відстань
    moving_chance = min(0.6, 0.3 + 0.05*level_index)  # шанс рухомої платформи

    current_y = screen_height - 50 - (level_index-1)*50
    min_platforms = 6 + level_index * 5 # мінімальна кількість платформ на рівень

    while len(platforms) < min_platforms or current_y > 50:
        if platforms:
            prev_x = platforms[-1].rect.x
            max_shift = max(50, screen_width // 4)
            min_x = max(0, prev_x - max_shift)
            max_x = min(screen_width - platform_width, prev_x + max_shift)
            x = random.randint(min_x, max_x)
        else:
            x = random.randint(screen_width // 4,
                               screen_width - platform_width - screen_width // 4)

        moving = random.random() < moving_chance
        speed = 1 + screen_width / 1000 if moving else 0

        plat = Platform(x, current_y, platform_width, platform_height, moving, speed)
        plat.min_x = max(0, x - screen_width // 6)
        plat.max_x = min(screen_width - platform_width, x + screen_width // 6)
        platforms.append(plat)

        current_y -= random.randint(step_min, step_max)

    top_platform_y = min(plat.rect.y for plat in platforms)  # найвища платформа
    flag = Flag(screen_width//2 - 25, top_platform_y - 50)  # флаг над нею
    return platforms, flag

# ===== ФУНКЦІЯ ПОКАЗУ ПОВІДОМЛЕНЬ =====
def show_message(screen, width, height, text_str, color=None, delay=1500):
    if color is None:
        color = RED
    font = pygame.font.SysFont("Arial", 60)
    text = font.render(text_str, True, color)
    screen.fill(WHITE)
    screen.blit(text, (width//2 - text.get_width()//2, height//2 - text.get_height()//2))
    pygame.display.flip()
    pygame.time.delay(delay)

# ===== ГОЛОВНА ФУНКЦІЯ ГРИ =====
def game(screen, width, height, start_level=1):
    max_level = 5
    level = start_level

    while level <= max_level:
        show_message(screen, width, height, f"Level {level}", delay=1000)

        platforms, flag = generate_platforms(width, height, level)
        lowest_plat = max(platforms, key=lambda p: p.rect.y)
        player = Player(lowest_plat.rect.x + (lowest_plat.rect.width - PLAYER_SIZE)//2,
                        lowest_plat.rect.y - PLAYER_SIZE)

        running_level = True
        while running_level:
            # ===== ОБРОБКА ПОДІЙ =====
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                elif event.type == pygame.VIDEORESIZE:
                    width, height = event.w, event.h
                    screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)

            # ===== КЕРУВАННЯ ГРАВЦЕМ =====
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                player.rect.x -= max(4, int(width / 200))
            if keys[pygame.K_RIGHT]:
                player.rect.x += max(4, int(width / 200))

            if player.rect.right < 0:
                player.rect.left = width
            elif player.rect.left > width:
                player.rect.right = 0

            # ===== ОНОВЛЕННЯ ПЛАТФОРМ =====
            for plat in platforms:
                plat.update()

            # ===== ОНОВЛЕННЯ ГРАВЦЯ =====
            player.update()

            # ===== КОЛІЗІЯ ГРАВЦЯ З ПЛАТФОРМАМИ =====
            for plat in platforms:
                if player.vel_y > 0 and player.rect.colliderect(plat.rect):
                    if player.rect.bottom <= plat.rect.bottom + 15:
                        player.rect.bottom = plat.rect.top
                        player.jump()

            # ===== ЗСУВ ПЛАТФОРМ ТА ГРАВЦЯ ВГОРУ =====
            if player.rect.y < height / 2:
                offset = int(height / 2 - player.rect.y)
                player.rect.y = int(height / 2)
                for plat in platforms:
                    plat.rect.y += offset

            # ===== ФЛАГ ЗАВЖДИ НАД НАЙВЕРХНЬОЮ ПЛАТФОРМОЮ =====
            top_platform_y = min(plat.rect.y for plat in platforms)
            flag.rect.y = top_platform_y - 50

            # ===== ПЕРЕХІД НА НАСТУПНИЙ РІВЕНЬ =====
            if player.rect.colliderect(flag.rect):
                show_message(screen, width, height, "Level Complete!", color=YELLOW, delay=1500)
                level += 1
                running_level = False
                break

            # ===== ПРОГРАШ =====
            if player.rect.top > height:
                show_message(screen, width, height, "Game Over!", color=RED, delay=1500)
                return

            # ===== МАЛЮВАННЯ ЕКРАНУ =====
            screen.fill(WHITE)
            for plat in platforms:
                pygame.draw.rect(screen, GREEN, plat.rect)
            pygame.draw.rect(screen, BLUE, player.rect)
            flag.draw(screen)
            pygame.display.flip()
            clock.tick(FPS)

    show_message(screen, width, height, "You Finished All Levels!", color=RED, delay=2000)
