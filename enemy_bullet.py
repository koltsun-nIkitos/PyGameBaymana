# enemy_bullet.py
import pygame
from settings import HEIGHT

class EnemyBullet(pygame.sprite.Sprite):
    """Пуля врагов (вниз)"""
    def __init__(self, x, y, dx=0, game=None):
        super().__init__()

        # если есть изображение или нет
        if game and hasattr(game, 'images'):
            self.image = game.images['bullet_enemy']
        else:
            self.image = pygame.Surface((10, 14))
            self.image.fill((255, 160, 60))
            
        self.rect = self.image.get_rect(center=(x, y))
        self.speed_y = 5
        self.dx = dx

    def update(self):
        """ отрисовка вниз """
        self.rect.x += self.dx
        self.rect.y += self.speed_y
        # проверка границ
        if self.rect.top > HEIGHT + 50 or self.rect.left < -200 or self.rect.right > 1200:
            self.kill()