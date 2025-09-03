import pygame, random, time, os
from settings import WIDTH, HEIGHT, FPS, BG_COLOR, MAX_LIVES, SPAWN_INTERVAL_FRAMES
from player import Player
from enemy import GreenEnemy, YellowEnemy, RedEnemy
from enemy_bullet import EnemyBullet
from powerup import maybe_drop_powerup, PowerUp
from leaderboard import Leaderboard

class Game:
    def __init__(self, username):
        pygame.init()
        # общие настройки
        pygame.display.set_caption("Shooter")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.username = username

        # состояние игры
        self.running = True  # общий цикл
        self.playing = True  # внутр цикл (сама игра)
        self.should_restart = False
        self.victory = False

        # статистика
        self.score = 0
        self.lives = MAX_LIVES
        self.level = 1
        self.max_level = 5

        # группы спрайтов
        self.all_sprites = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()

        # загрузка изображений
        self._load_images()

        # игрок
        self.player = Player((WIDTH // 2, HEIGHT - 60), self)
        self.all_sprites.add(self.player)

        # создание очереди
        self.spawn_queue = []
        self.spawn_timer = 0
        self.spawn_interval = SPAWN_INTERVAL_FRAMES

        # числа уровня
        self.total_enemies = 0
        self.killed_enemies = 0

        # шрифты
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 64)

        # рейтинг
        self.leaderboard = Leaderboard()

        # запускаем первый уровень
        self.start_level(self.level)

    def _load_images(self):
        """Загрузка всех изображений"""
        self.images = {}
        try:
            self.images['player'] = pygame.image.load('assets/img/player.png').convert_alpha()
            self.images['bullet_player'] = pygame.image.load('assets/img/bullet_player.png').convert_alpha()
            self.images['bullet_enemy'] = pygame.image.load('assets/img/bullet_enemy.png').convert_alpha()
            self.images['enemy1'] = pygame.image.load('assets/img/enemy1.png').convert_alpha()
            self.images['enemy2'] = pygame.image.load('assets/img/enemy2.png').convert_alpha()
            self.images['enemy3'] = pygame.image.load('assets/img/enemy3.png').convert_alpha()
            
            # масштабирование (т.к. картинки у меня крупные из общего доступа нашел, обрезал, удалял фон)
            self.images['enemy1'] = pygame.transform.scale(self.images['enemy1'], (30, 30))
            self.images['enemy2'] = pygame.transform.scale(self.images['enemy2'], (40, 40))
            self.images['enemy3'] = pygame.transform.scale(self.images['enemy3'], (50, 50))
            self.images['bullet_player'] = pygame.transform.scale(self.images['bullet_player'], (8, 14))
            self.images['bullet_enemy'] = pygame.transform.scale(self.images['bullet_enemy'], (10, 14))
            self.images['player'] = pygame.transform.scale(self.images['player'], (40, 40))

        except pygame.error as e:
            print(f"Ошибка загрузки изображений: {e}")
            # Заглушки если изображения не найдены
            self.images['player'] = pygame.Surface((40, 40))
            self.images['player'].fill((80, 200, 120))
            self.images['bullet_player'] = pygame.Surface((8, 14))
            self.images['bullet_player'].fill((100, 255, 100))
            self.images['bullet_enemy'] = pygame.Surface((10, 14))
            self.images['bullet_enemy'].fill((255, 160, 60))
            self.images['enemy1'] = pygame.Surface((40, 40))
            self.images['enemy1'].fill((0, 255, 0))
            self.images['enemy2'] = pygame.Surface((40, 40))
            self.images['enemy2'].fill((255, 255, 0))
            self.images['enemy3'] = pygame.Surface((40, 40))
            self.images['enemy3'].fill((255, 0, 0))

    def start_level(self, level):
        """Формирование очереди врагов для уровня (они постепенно появятся)"""
        self.enemies.empty()
        self.spawn_queue.clear()
        self.enemy_bullets.empty()
        self.player_bullets.empty()
        self.powerups.empty()
        self.all_sprites = pygame.sprite.Group()
        self.all_sprites.add(self.player)

        self.killed_enemies = 0

        # конфигурации врагов по уровням 
        if level == 1:
            wave = [("green", 5)]
        elif level == 2:
            wave = [("green", 6), ("yellow", 2)]
        elif level == 3:
            wave = [("green", 5), ("yellow", 3), ("red", 1)]
        elif level == 4:
            wave = [("green", 4), ("yellow", 4), ("red", 2)]
        else: # 5-ый (можно добавлять ещё)
            wave = [("green", 3), ("yellow", 5), ("red", 3)]

        # очередь spawn_queue содержит экземпляры врагов
        for etype, count in wave:
            for _ in range(count):
                side = random.choice(["top", "left", "right"])
                if etype == "green":
                    e = GreenEnemy(side=side, game=self)
                elif etype == "yellow":
                    e = YellowEnemy(side=side, game=self)
                else:
                    e = RedEnemy(side=side, game=self)
                self.spawn_queue.append(e)

        random.shuffle(self.spawn_queue)
        self.total_enemies = len(self.spawn_queue)
        self.spawn_timer = 0

    def run(self):
        """Запуск уровня или игры"""
        while self.running:
            self.playing = True
            # основной цикл уровня
            while self.playing:
                dt = self.clock.tick(FPS)
                self._handle_events()
                self._update()
                self._draw()
            # прошёл игру или игра окончена или уровень завершён
            if self.lives <= 0:
                # игра окончена - добавление результата в рейтинг
                self.leaderboard.add_score(self.username, self.score)
                action = self._game_over_screen()
                if action == "restart": # Если перезапуск, запускаем заново
                    return True
                else:
                    return False
            elif self.victory:
                # Победа - добавляем результат в рейтинг
                self.leaderboard.add_score(self.username, self.score)
                action = self._victory_screen()
                if action == "restart":
                    return True
                else:
                    return False
            else:
                # уровень завершён
                if self.level < self.max_level:
                    self.level += 1
                    self.start_level(self.level)
                else:
                    # последний уровень пройден
                    self.victory = True

        return False

    def _handle_events(self):
        for event in pygame.event.get():
            # выходы и игры
            if event.type == pygame.QUIT:
                self.playing = False
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.playing = False
                    self.running = False

        #стрелки
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)

    def _update(self):
        """Создание врагов по очереди с интервалом"""
        if self.spawn_queue:
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_interval:
                enemy = self.spawn_queue.pop()
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)
                self.spawn_timer = 0

        # авто-стрельба игрока
        self.player.auto_shoot(self.player_bullets, self.all_sprites)

        # обновляем все спрайты
        self.all_sprites.update()

        # враги стреляют
        for enemy in list(self.enemies):
            enemy.shoot_timer += 1
            if enemy.shoot_timer >= enemy.fire_rate_frames:
                if enemy.__class__.__name__ == "RedEnemy":
                    # красный стреляют двумя параллельными пулями
                    b1 = EnemyBullet(enemy.rect.centerx - 10, enemy.rect.bottom, dx=0, game=self)
                    b2 = EnemyBullet(enemy.rect.centerx + 10, enemy.rect.bottom, dx=0, game=self)
                    self.enemy_bullets.add(b1, b2)
                    self.all_sprites.add(b1, b2)
                else:
                    # все остальные по одной
                    b = EnemyBullet(enemy.rect.centerx, enemy.rect.bottom, game=self)
                    self.enemy_bullets.add(b)
                    self.all_sprites.add(b)
                enemy.shoot_timer = 0

        # попадание пуль игрока по врагам
        hits = pygame.sprite.groupcollide(self.enemies, self.player_bullets, False, True)
        for enemy, bullets in hits.items():
            for _ in bullets:
                died = enemy.hit()
                if died:
                    # убит враг
                    self.score += enemy.score_value
                    # шанс выпадения бонуса
                    pu = maybe_drop_powerup(enemy.rect.centerx, enemy.rect.centery)
                    if pu:
                        self.powerups.add(pu)
                        self.all_sprites.add(pu)
                    enemy.kill()
                    self.killed_enemies += 1
                    break  # если умер — больше не обрабатываем по этому врагу

        # подбор бонусов
        collected = pygame.sprite.spritecollide(self.player, self.powerups, True)
        for pu in collected:
            if isinstance(pu, PowerUp):
                if pu.kind == "health":
                    if self.lives < MAX_LIVES:
                        self.lives += 1
                elif pu.kind == "weapon":
                    if self.player.weapon_level < 4:
                        self.player.weapon_level += 1

        # попадания пуль врагов в игрока
        enemy_hits = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
        if enemy_hits:
            self.lives -= len(enemy_hits)
            if self.lives <= 0:
                self.playing = False
                return

        # столкновения с телом врага
        body_hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
        if body_hits:
            self.lives -= len(body_hits)
            self.killed_enemies += len(body_hits)  # столкнувшийся враг исчезает
            if self.lives <= 0:
                self.playing = False
                return

        # условие окончания уровня: все враги убиты (и больше нет в очереди)
        if self.killed_enemies >= self.total_enemies and not self.spawn_queue:
            # если это последний уровень победа
            if self.level >= self.max_level:
                self.victory = True
                self.playing = False
            else:
                # переход к следующему уровню — краткая пауза
                self.playing = False

    def _draw(self):
        """Отрисовка статистики"""
        self.screen.fill(BG_COLOR)
        self.all_sprites.draw(self.screen)

        hud = self.font.render(f"{self.username}  |  Очки: {self.score}  |  Жизни: {self.lives}  |  Уровень: {self.level}  |  Оружие: {self.player.weapon_level}", True, (240, 240, 240))
        self.screen.blit(hud, (10, 8))

        pygame.display.flip()

    def __del__(self):
        """Закрытие соединения с базой"""
        if hasattr(self, 'leaderboard'):
            self.leaderboard.close()

    def _game_over_screen(self):
        """Экран Game Over с рейтингом. Возвращаем 'restart' или 'quit'."""
        while True:
            self.screen.fill((10, 10, 10))
            text = self.big_font.render("GAME OVER!", True, (220, 80, 80))
            sub = self.font.render(f"Очки: {self.score}    {self.username}", True, (200, 200, 200))
            
            # показываем топ-5 игроков
            top_players = self.leaderboard.get_top(5)
            y_offset = HEIGHT // 2 + 20
            
            leader_text = self.font.render("ТОП Игроков:", True, (180, 180, 250))
            self.screen.blit(leader_text, (WIDTH // 2 - leader_text.get_width() // 2, y_offset))
            
            for i, player in enumerate(top_players):
                player_text = self.font.render(f"{i+1}. {player['username']}: {player['score']}", True, (200, 200, 200))
                self.screen.blit(player_text, (WIDTH // 2 - player_text.get_width() // 2, y_offset + 30 + i*25))
            
            tip = self.font.render("R — Заново | Q — выйти", True, (180, 180, 180))
            self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, y_offset + 180))
            
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 3))
            self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 - 30))
            
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        # заново начнём с уровня 1, сброс статистики
                        self.lives = MAX_LIVES
                        self.score = 0
                        self.level = 1
                        self.victory = False
                        self.start_level(self.level)
                        self.playing = True
                        return "restart"
                    if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        return "quit"
            self.clock.tick(15)

    def _victory_screen(self):
        """Экран победы с рейтингом"""
        while True:
            self.screen.fill((8, 30, 8))
            text = self.big_font.render("Победа!", True, (200, 220, 120))
            sub = self.font.render(f"Финальный счёт: {self.score}    {self.username}", True, (220, 220, 220))
            
            # показываем топ-5 игроков
            top_players = self.leaderboard.get_top(5)
            y_offset = HEIGHT // 2 + 20
            
            leader_text = self.font.render("ТОП игроков:", True, (180, 180, 250))
            self.screen.blit(leader_text, (WIDTH // 2 - leader_text.get_width() // 2, y_offset))
            
            for i, player in enumerate(top_players):
                player_text = self.font.render(f"{i+1}. {player['username']}: {player['score']}", True, (200, 200, 200))
                self.screen.blit(player_text, (WIDTH // 2 - player_text.get_width() // 2, y_offset + 30 + i*25))
            
            tip = self.font.render("R — заново | Q — выйти", True, (180, 180, 180))
            self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, y_offset + 180))
            
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 3))
            self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 - 30))
            
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.lives = MAX_LIVES
                        self.score = 0
                        self.level = 1
                        self.victory = False
                        self.start_level(self.level)
                        self.playing = True
                        return "restart"
                    if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        return "quit"
            self.clock.tick(15)