import pygame

class PlayerBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx=0):
        """Инициализация пули"""
        super().__init__()
        self.image = pygame.Surface((8, 14))
        self.image.fill((100, 255, 100))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed_y = -9
        self.dx = dx

    def update(self):
        """Обновление пули (вверх)"""
        self.rect.x += self.dx
        self.rect.y += self.speed_y
        # если вышла за экран — удалить
        if self.rect.bottom < 0 or self.rect.left > 1000 or self.rect.right < -200:
            self.kill()
