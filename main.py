import math
import random
import sys
import pygame

# Snake.io-inspired arcade game built with Pygame.
WIDTH, HEIGHT = 1100, 720
WORLD_SIZE = 3200
FPS = 60
SEGMENT_GAP = 13
PLAYER_SPEED = 3.2
BOOST_SPEED = 5.0
BOT_COUNT = 8
FOOD_COUNT = 260

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Snake.io")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont("arial", 22)
SMALL = pygame.font.SysFont("arial", 16)
BIG = pygame.font.SysFont("arial", 56, bold=True)

BACKGROUND = (17, 24, 34)
GRID = (25, 34, 46)
WHITE = (240, 244, 250)
COLORS = [
    (72, 190, 130), (245, 105, 90), (95, 155, 245),
    (245, 190, 75), (190, 115, 225), (70, 205, 210),
    (240, 130, 185), (160, 205, 90)
]


def clamp(value, low, high):
    return max(low, min(high, value))


def random_world_point():
    margin = 100
    return pygame.Vector2(
        random.randint(margin, WORLD_SIZE - margin),
        random.randint(margin, WORLD_SIZE - margin)
    )


class Food:
    def __init__(self, pos=None):
        self.pos = pos or random_world_point()
        self.value = random.choice([1, 1, 1, 2, 3])
        self.color = random.choice([
            (255, 105, 105), (255, 205, 80),
            (100, 220, 150), (100, 175, 255), (220, 130, 255)
        ])
        self.radius = 3 + self.value

    def draw(self, surface, camera):
        p = self.pos - camera
        if -15 < p.x < WIDTH + 15 and -15 < p.y < HEIGHT + 15:
            pygame.draw.circle(surface, self.color, (int(p.x), int(p.y)), self.radius)
            pygame.draw.circle(surface, WHITE, (int(p.x), int(p.y)), max(1, self.radius // 3))


class Snake:
    def __init__(self, name, pos, color, is_player=False):
        self.name = name
        self.color = color
        self.is_player = is_player
        self.radius = 10 if is_player else 9
        self.length = 18 if is_player else random.randint(12, 22)
        self.angle = random.random() * math.tau
        self.speed = PLAYER_SPEED
        self.alive = True
        self.score = 0
        self.ai_turn = random.choice([-1, 1])
        self.ai_timer = random.randint(20, 90)
        self.segments = [
            pygame.Vector2(pos.x - math.cos(self.angle) * i * SEGMENT_GAP,
                           pos.y - math.sin(self.angle) * i * SEGMENT_GAP)
            for i in range(self.length)
        ]

    @property
    def head(self):
        return self.segments[0]

    def steer(self, target_angle, amount=0.075):
        diff = (target_angle - self.angle + math.pi) % math.tau - math.pi
        self.angle += clamp(diff, -amount, amount)

    def move(self, boosting=False):
        speed = BOOST_SPEED if boosting and self.length > 8 else PLAYER_SPEED
        direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        new_head = self.head + direction * speed
        new_head.x = clamp(new_head.x, 15, WORLD_SIZE - 15)
        new_head.y = clamp(new_head.y, 15, WORLD_SIZE - 15)
        self.segments.insert(0, new_head)

        # Each body segment follows the segment ahead at a fixed distance.
        for index in range(1, len(self.segments)):
            previous = self.segments[index - 1]
            current = self.segments[index]
            offset = current - previous
            distance = offset.length()
            if distance > SEGMENT_GAP:
                self.segments[index] = previous + offset * (SEGMENT_GAP / distance)

        target_count = max(8, self.length)
        while len(self.segments) > target_count:
            self.segments.pop()

    def grow(self, amount=1):
        self.length += amount
        self.score += amount

    def shrink(self):
        if self.length > 8:
            self.length -= 1
            self.score = max(0, self.score - 1)

    def update_bot(self, foods, player):
        self.ai_timer -= 1
        if self.ai_timer <= 0:
            self.ai_timer = random.randint(25, 90)
            self.ai_turn = random.choice([-1, 1])

        # Seek nearby food, while steering away from the player.
        target = min(foods, key=lambda f: self.head.distance_squared_to(f.pos))
        desired = math.atan2(target.pos.y - self.head.y, target.pos.x - self.head.x)
        if self.head.distance_to(player.head) < 260:
            away = self.head - player.head
            if away.length_squared() > 0:
                desired = math.atan2(away.y, away.x)
        else:
            desired += self.ai_turn * 0.12
        self.steer(desired, 0.045)
        self.move()

    def draw(self, surface, camera):
        visible = self.segments[::1]
        for index in range(len(visible) - 1, -1, -1):
            point = visible[index] - camera
            if -30 < point.x < WIDTH + 30 and -30 < point.y < HEIGHT + 30:
                radius = max(5, self.radius - (index / max(1, len(visible))) * 2)
                pygame.draw.circle(surface, self.color, (int(point.x), int(point.y)), int(radius))
        head = self.head - camera
        pygame.draw.circle(surface, self.color, (int(head.x), int(head.y)), self.radius + 1)
        eye_dir = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        side = pygame.Vector2(-eye_dir.y, eye_dir.x)
        for sign in (-1, 1):
            eye = head + eye_dir * 4 + side * sign * 4
            pygame.draw.circle(surface, WHITE, (int(eye.x), int(eye.y)), 3)
            pupil = eye + eye_dir * 1.5
            pygame.draw.circle(surface, (20, 25, 30), (int(pupil.x), int(pupil.y)), 1)


def make_foods():
    return [Food() for _ in range(FOOD_COUNT)]


def draw_world(surface, camera):
    surface.fill(BACKGROUND)
    grid_size = 100
    start_x = int(camera.x // grid_size) * grid_size
    start_y = int(camera.y // grid_size) * grid_size
    for x in range(start_x, int(camera.x + WIDTH) + grid_size, grid_size):
        sx = int(x - camera.x)
        pygame.draw.line(surface, GRID, (sx, 0), (sx, HEIGHT))
    for y in range(start_y, int(camera.y + HEIGHT) + grid_size, grid_size):
        sy = int(y - camera.y)
        pygame.draw.line(surface, GRID, (0, sy), (WIDTH, sy))


def draw_hud(surface, player, bots):
    score_text = FONT.render(f"Length: {player.length}", True, WHITE)
    surface.blit(score_text, (22, 18))
    hint = SMALL.render("Move: mouse or WASD / arrows    Boost: hold SPACE or left mouse", True, (185, 198, 215))
    surface.blit(hint, (22, 49))

    ranked = sorted([player] + bots, key=lambda s: s.length, reverse=True)[:5]
    panel = pygame.Rect(WIDTH - 205, 15, 188, 160)
    pygame.draw.rect(surface, (12, 18, 27), panel, border_radius=12)
    pygame.draw.rect(surface, (65, 78, 96), panel, 1, border_radius=12)
    surface.blit(FONT.render("LEADERBOARD", True, WHITE), (panel.x + 13, panel.y + 10))
    for i, snake in enumerate(ranked):
        label = f"{i + 1}. {snake.name[:12]}  {snake.length}"
        color = snake.color
        surface.blit(SMALL.render(label, True, color), (panel.x + 13, panel.y + 43 + i * 22))


def draw_minimap(surface, player, bots):
    size = 130
    rect = pygame.Rect(18, HEIGHT - size - 18, size, size)
    pygame.draw.rect(surface, (10, 15, 23), rect, border_radius=8)
    pygame.draw.rect(surface, (75, 88, 105), rect, 1, border_radius=8)

    def map_point(pos):
        return (rect.x + int(pos.x / WORLD_SIZE * size),
                rect.y + int(pos.y / WORLD_SIZE * size))

    for bot in bots:
        pygame.draw.circle(surface, bot.color, map_point(bot.head), 3)
    pygame.draw.circle(surface, WHITE, map_point(player.head), 4)


def new_game():
    player = Snake("YOU", pygame.Vector2(WORLD_SIZE / 2, WORLD_SIZE / 2), (70, 220, 145), True)
    bots = []
    for i in range(BOT_COUNT):
        bot = Snake(f"Bot-{i + 1}", random_world_point(), COLORS[i % len(COLORS)])
        bots.append(bot)
    return player, bots, make_foods()


player, bots, foods = new_game()
game_over = False
running = True

while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
        elif event.type == pygame.KEYDOWN and game_over and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            player, bots, foods = new_game()
            game_over = False

    if not game_over:
        keys = pygame.key.get_pressed()
        camera = player.head - pygame.Vector2(WIDTH / 2, HEIGHT / 2)
        mouse_world = pygame.Vector2(pygame.mouse.get_pos()) + camera
        mouse_delta = mouse_world - player.head

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.steer(player.angle - 0.08, 0.09)
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.steer(player.angle + 0.08, 0.09)
        elif keys[pygame.K_UP] or keys[pygame.K_w]:
            pass
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            pass
        elif mouse_delta.length_squared() > 100:
            player.steer(math.atan2(mouse_delta.y, mouse_delta.x), 0.095)

        boosting = keys[pygame.K_SPACE] or pygame.mouse.get_pressed()[0]
        if boosting and player.length > 8:
            player.shrink()
            if random.random() < 0.35:
                foods.append(Food(player.head.copy()))
        player.move(boosting)

        for bot in bots:
            bot.update_bot(foods, player)

        # Eat food.
        for snake in [player] + bots:
            for food in foods[:]:
                if snake.head.distance_to(food.pos) < snake.radius + food.radius + 3:
                    snake.grow(food.value)
                    foods.remove(food)
                    foods.append(Food())

        # Collision with another snake's body.
        for bot in bots:
            for segment in bot.segments[5:]:
                if player.head.distance_to(segment) < player.radius + bot.radius - 1:
                    game_over = True
                    break
            if game_over:
                break

        # Bots that hit the player or one another are respawned.
        for bot in bots:
            collided = False
            for other in [player] + [b for b in bots if b is not bot]:
                for segment in other.segments[5:]:
                    if bot.head.distance_to(segment) < bot.radius + other.radius - 1:
                        collided = True
                        break
                if collided:
                    break
            if collided:
                bot.length = max(10, bot.length - 4)
                bot.angle = random.random() * math.tau
                spawn = random_world_point()
                bot.segments = [
                    pygame.Vector2(
                        spawn.x - math.cos(bot.angle) * i * SEGMENT_GAP,
                        spawn.y - math.sin(bot.angle) * i * SEGMENT_GAP
                    )
                    for i in range(bot.length)
                ]

        # World border collision.
        if player.head.x <= 16 or player.head.x >= WORLD_SIZE - 16 or player.head.y <= 16 or player.head.y >= WORLD_SIZE - 16:
            game_over = True

    camera = player.head - pygame.Vector2(WIDTH / 2, HEIGHT / 2)
    draw_world(screen, camera)

    # Draw a subtle world boundary when it is on screen.
    boundary = pygame.Rect(int(-camera.x), int(-camera.y), WORLD_SIZE, WORLD_SIZE)
    pygame.draw.rect(screen, (80, 95, 115), boundary, 4)

    for food in foods:
        food.draw(screen, camera)
    for bot in bots:
        bot.draw(screen, camera)
    player.draw(screen, camera)
    draw_hud(screen, player, bots)
    draw_minimap(screen, player, bots)

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        screen.blit(overlay, (0, 0))
        title = BIG.render("GAME OVER", True, WHITE)
        score = FONT.render(f"Your length: {player.length}", True, WHITE)
        restart = FONT.render("Press ENTER to play again  |  ESC to quit", True, (190, 205, 220))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55)))
        screen.blit(score, score.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 5)))
        screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))

    pygame.display.flip()

pygame.quit()
sys.exit()
