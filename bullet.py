import pygame
from settings import HEIGHT

class Bullet(pygame.sprite.Sprite):
    """ Пуля игрока """
    def __init__(self, x, y, game):
        super().__init__()
        self.image = game.images['bullet_player']
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 5

    def update(self):
        """ Отрисовка пули (вверх) """
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()