import pygame
from menu import Menu
from game import Game

def main():
    pygame.init()
    # окно меню
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Shooter - Menu")
    menu = Menu(screen)
    username = menu.run() # имя пользователя (запрос)
    if not username:
        pygame.quit()
        return

    # игровой цикл
    while True:
        game = Game(username)
        restart = game.run()
        if not restart:
            break

    pygame.quit()

if __name__ == "__main__":
    main()
