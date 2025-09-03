import pygame, random
from settings import HEIGHT

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, kind, x, y):
        super().__init__()
        self.kind = kind  # жизнь или оружие
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        if kind == "health":
            # красный крестик на прозрачном фоне
            pygame.draw.rect(self.image, (200, 0, 0), (2, 2, 16, 16))
            pygame.draw.rect(self.image, (255, 255, 255), (8, 2, 4, 16))
            pygame.draw.rect(self.image, (255, 255, 255), (2, 8, 16, 4))
        else:
            # синяя звезда 
            pygame.draw.polygon(self.image, (0, 150, 255),
                                [(10, 0), (13, 7), (20, 10), (13, 13),
                                 (10, 20), (7, 13), (0, 10), (7, 7)])
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT + 50:
            self.kill()

def maybe_drop_powerup(x, y):
    """Шанс на выпадение: 10% здоровье, 10% оружие"""
    roll = random.random()
    if roll < 0.10:
        return PowerUp("health", x, y)
    elif roll < 0.20:
        return PowerUp("weapon", x, y)
    return None
