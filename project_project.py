from pygame import *
from random import *
import math
import sys

pygame.init()

# Настройки экрана
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Shooter")

# Цвета
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)

# Игрок
player_size = 40
player_pos = [WIDTH // 2, HEIGHT - 2 * player_size]
player_speed = 7

# Пули
bullets = []
bullet_speed = 12

# Враги
enemies = []
enemy_size = 40
enemy_speed = 3
spawn_timer = 0

# Счётчик убитых врагов
score = 0
font = pygame.font.SysFont('Arial', 32)

# Игровой цикл
clock = pygame.time.Clock()
running = True

def check_collision(rect1, rect2):
    """Проверка столкновения двух прямоугольников"""
    return (rect1[0] < rect2[0] + rect2[2] and
            rect1[0] + rect1[2] > rect2[0] and
            rect1[1] < rect2[1] + rect2[3] and
            rect1[1] + rect1[3] > rect2[1])

while running:
    screen.fill(BLACK)

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Стрельба по ЛКМ
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            dx = mouse_x - player_pos[0]
            dy = mouse_y - player_pos[1]
            dist = math.hypot(dx, dy)
            if dist > 0:
                bullets.append({
                    'x': player_pos[0] + player_size // 2,
                    'y': player_pos[1] + player_size // 2,
                    'vx': (dx / dist) * bullet_speed,
                    'vy': (dy / dist) * bullet_speed
                })

    # Управление игроком (WASD)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] and player_pos[0] > 0:
        player_pos[0] -= player_speed
    if keys[pygame.K_d] and player_pos[0] < WIDTH - player_size:
        player_pos[0] += player_speed
    if keys[pygame.K_w] and player_pos[1] > 0:
        player_pos[1] -= player_speed
    if keys[pygame.K_s] and player_pos[1] < HEIGHT - player_size:
        player_pos[1] += player_speed

    # Отрисовка игрока
    pygame.draw.rect(screen, GREEN, (*player_pos, player_size, player_size))
    player_rect = (*player_pos, player_size, player_size)

    # Обновление и отрисовка пуль
    for bullet in bullets[:]:
        bullet['x'] += bullet['vx']
        bullet['y'] += bullet['vy']
        pygame.draw.circle(screen, WHITE, (int(bullet['x']), int(bullet['y'])), 6)
        # Удаление пули за экраном
        if not (0 <= bullet['x'] <= WIDTH and 0 <= bullet['y'] <= HEIGHT):
            bullets.remove(bullet)

    # Спавн врагов
    spawn_timer += 1
    if spawn_timer > 40:  # каждые ~0.7 сек.
        enemies.append({
            'x': random.randint(0, WIDTH - enemy_size),
            'y': -enemy_size,
            'hp': 3,
            'speed': enemy_speed + random.random()
        })
        spawn_timer = 0

    # Обновление и отрисовка врагов + проверка столкновений
    for enemy in enemies[:]:
        enemy['y'] += enemy['speed']
        color = RED if enemy['hp'] > 1 else ORANGE
        enemy_rect = (enemy['x'], enemy['y'], enemy_size, enemy_size)
        pygame.draw.rect(screen, color, enemy_rect)

        # Проверка попадания по врагу
        for bullet in bullets[:]:
            if check_collision(
                (int(bullet['x'])-3, int(bullet['y'])-3, 6, 6),
                enemy_rect
            ):
                enemy['hp'] -= 1
                bullets.remove(bullet)
                if enemy['hp'] <= 0:
                    enemies.remove(enemy)
                    score += 100  # +100 очков за убийство
                    break

        # Проверка столкновения с игроком (Game Over)
        if check_collision(enemy_rect, player_rect):
            game_over_text = font.render("СТОЛКНОВЕНИЕ! ИГРА ОКОНЧЕНА", True, WHITE)
            screen.blit(game_over_text, (WIDTH//2 - 250, HEIGHT//2))
            pygame.display.flip()
            pygame.time.wait(2000) # Пауза 2 сек.
            running = False # Завершение игры

        # Удаление врагов за экраном (на всякий случай)
        if enemy['y'] > HEIGHT:
            enemies.remove(enemy)

    # Отрисовка счёта
    score_text = font.render(f"Очки: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
