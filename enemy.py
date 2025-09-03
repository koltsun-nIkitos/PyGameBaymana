# enemy.py
import pygame
import random
from settings import WIDTH, HEIGHT

class BaseEnemy(pygame.sprite.Sprite):
    """ Класс врага """
    def __init__(self, color, health, score_value, speed, shoot_delay, shape="rect", side="top", game=None):
        super().__init__()
        self.health = health
        self.score_value = score_value
        self.speed = speed
        self.shoot_delay = shoot_delay
        self.shape = shape
        self.side = side
        self.game = game

        # загрузка изображений, или фигур, если нет изобраений
        if game and hasattr(game, 'images'):
            if shape == "rect":  # зелёный враг
                self.image = game.images['enemy1']
            elif shape == "circle":  # жёлтый враг
                self.image = game.images['enemy2']
            elif shape == "triangle":  # красный враг
                self.image = game.images['enemy3']
        else:
            if shape == "rect":
                self.image = pygame.Surface((30, 30))
                self.image.fill(color)
            elif shape == "circle":
                self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
                pygame.draw.circle(self.image, color, (20, 20), 20)
            elif shape == "triangle":
                self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.polygon(self.image, color, [(25, 0), (50, 50), (0, 50)])

        self.rect = self.image.get_rect()
        self.set_start_position()

        # таймеры
        self.last_shot = pygame.time.get_ticks()
        self.shoot_timer = 0
        self.fire_rate_frames = shoot_delay // 16

    def set_start_position(self):
        """Начальная позиция врага (разное от стороны появления)"""
        if self.side == "top":
            self.rect.x = random.randint(0, WIDTH - self.rect.width)
            self.rect.y = -random.randint(50, 300)
        elif self.side == "left":
            self.rect.x = -self.rect.width
            self.rect.y = random.randint(50, HEIGHT // 2)
        elif self.side == "right":
            self.rect.x = WIDTH
            self.rect.y = random.randint(50, HEIGHT // 2)
        else:  # по умолчанию сверху
            self.rect.x = random.randint(0, WIDTH - self.rect.width)
            self.rect.y = -random.randint(50, 300)

    def update(self):
        """ отрисовка новых позиций врагов """
        if self.side == "top":
            self.rect.y += self.speed
        elif self.side == "left":
            self.rect.x += self.speed
            self.rect.y += self.speed // 2
        elif self.side == "right":
            self.rect.x -= self.speed
            self.rect.y += self.speed // 2

        # Если ушёл за границу экрана — появится сверху
        if self.rect.top > HEIGHT or self.rect.left > WIDTH or self.rect.right < 0:
            self.set_start_position()
            
    def hit(self):
        """Нанесен урон (врагу)"""
        self.health -= 1
        if self.health <= 0:
            self.kill()  # удалить спрайт
            return True # враг убит
        return False

class GreenEnemy(BaseEnemy):
    """Инициализация зеленого врага"""
    def __init__(self, side="top", game=None):
        super().__init__(color=(0, 255, 0), health=1, score_value=10, speed=2,
                         shoot_delay=2000, shape="rect", side=side, game=game)


class YellowEnemy(BaseEnemy):
    """Инициализация желтого врага"""
    def __init__(self, side="top", game=None):
        super().__init__(color=(255, 255, 0), health=2, score_value=20, speed=3,
                         shoot_delay=1200, shape="circle", side=side, game=game)


class RedEnemy(BaseEnemy):
    """Инициализация красного врага"""
    def __init__(self, side="top", game=None):
        super().__init__(color=(255, 0, 0), health=3, score_value=30, speed=3,
                         shoot_delay=1000, shape="triangle", side=side, game=game)