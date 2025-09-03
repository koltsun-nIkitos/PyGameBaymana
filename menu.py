# menu.py
import pygame
from settings import WIDTH, HEIGHT, BG_COLOR
from leaderboard import Leaderboard

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 56)
        self.small_font = pygame.font.Font(None, 28)
        self.username = ""
        self.active = True
        self.leaderboard = Leaderboard()
        self.show_leaderboard = False

    def run(self):
        """ Запуск"""
        clock = pygame.time.Clock()
        while self.active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.active = False
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if self.username.strip():
                            self.active = False
                            return self.username.strip()
                    elif event.key == pygame.K_BACKSPACE:
                        self.username = self.username[:-1]
                    elif event.key == pygame.K_TAB:
                        self.show_leaderboard = not self.show_leaderboard
                    elif event.key == pygame.K_ESCAPE:
                        self.active = False
                        return None
                    else:
                        if len(self.username) < 12 and event.unicode.isprintable():
                            self.username += event.unicode

            self.screen.fill(BG_COLOR)

            if self.show_leaderboard:
                self._draw_leaderboard()
            else:
                self._draw_input()

            pygame.display.flip()
            clock.tick(30)
        
        # Закрываем соединение при выходе из меню
        self.leaderboard.close()
        return self.username.strip() if self.username.strip() else None
    
    def _draw_input(self):
        title = self.font.render("Введите никнейм:", True, (220, 220, 220))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 4))

        user_surf = self.font.render(self.username or "_", True, (255, 230, 120))
        self.screen.blit(user_surf, (WIDTH // 2 - user_surf.get_width() // 2, HEIGHT // 2 - 20))

        tip = self.small_font.render("ENTER — старт | TAB — рейтинг | ESC — выход", True, (180, 180, 180))
        self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, HEIGHT - 80))
    
    def _draw_leaderboard(self):
        title = self.font.render("Топ игроков:", True, (220, 220, 220))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))

        top_players = self.leaderboard.get_top(5)
        
        if not top_players:
            no_data = self.small_font.render("Пока нет результатов", True, (150, 150, 150))
            self.screen.blit(no_data, (WIDTH // 2 - no_data.get_width() // 2, 150))
        else:
            for i, player in enumerate(top_players):
                player_text = self.small_font.render(f"{i+1}. {player['username']}: {player['score']}", True, (200, 200, 200))
                self.screen.blit(player_text, (WIDTH // 2 - player_text.get_width() // 2, 120 + i*40))

        tip = self.small_font.render("TAB — назад | ESC — выход", True, (180, 180, 180))
        self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, HEIGHT - 80))