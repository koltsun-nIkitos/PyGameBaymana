# player.py
import pygame
from settings import PLAYER_COLOR, PLAYER_SIZE, PLAYER_SPEED, WIDTH, HEIGHT

class Player(pygame.sprite.Sprite):
    """Инициализация игрока"""
    def __init__(self, pos, game=None):
        super().__init__()
        if game and hasattr(game, 'images'):
            self.image = game.images['player']
        else:
            self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
            self.image.fill(PLAYER_COLOR)
        
        self.rect = self.image.get_rect(center=pos)

        self.vx = 0
        self.vy = 0
        self.speed = PLAYER_SPEED

        # оружие
        self.weapon_level = 1  # 1..4
        self.fire_delay = 400  # миллисекунд между выстрелами
        self.last_shot = 0

    def handle_input(self, keys):
        """Обработка событий"""
        self.vx = self.vy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.vy = self.speed

    def update(self):
        """Обновление позиций"""
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

    def auto_shoot(self, bullets_group, all_sprites):
        """Авто-стрельба в зависимости от уровня оружия"""
        now = pygame.time.get_ticks()
        if now - self.last_shot < self.fire_delay:
            return
        # импорт внутри функции
        from player_bullet import PlayerBullet

        bullets = []
        cx = self.rect.centerx
        top = self.rect.top

        if self.weapon_level == 1:
            bullets.append(PlayerBullet(cx, top))
        elif self.weapon_level == 2:
            bullets.append(PlayerBullet(cx - 10, top))
            bullets.append(PlayerBullet(cx + 10, top))
        elif self.weapon_level == 3:
            bullets.append(PlayerBullet(cx, top))
            bullets.append(PlayerBullet(cx - 15, top))
            bullets.append(PlayerBullet(cx + 15, top))
        else:  # level >=4
            # три вертикальные + две боковые от центра
            bullets.append(PlayerBullet(cx, top))
            bullets.append(PlayerBullet(cx - 15, top))
            bullets.append(PlayerBullet(cx + 15, top))
            # боковые (из краёв корпуса)
            bullets.append(PlayerBullet(self.rect.left, self.rect.centery))
            bullets.append(PlayerBullet(self.rect.right, self.rect.centery))

        for b in bullets:
            bullets_group.add(b)
            all_sprites.add(b)

        self.last_shot = now