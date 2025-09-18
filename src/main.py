# src/main.py
import pygame
import sys
from .settings import *
from . import game_states
from .screens.main_menu import MainMenu
from .screens.game_screen import GameScreen

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Fire Dark RPG")
    clock = pygame.time.Clock()

    state = game_states.MENU
    menu = MainMenu(screen)
    game = GameScreen(screen)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if state == game_states.MENU:
                result = menu.handle_event(event)
                if result == game_states.GAME:
                    state = game_states.GAME

            elif state == game_states.GAME:
                result = game.handle_event(event)
                if result == game_states.MENU:
                    state = game_states.MENU

        if state == game_states.MENU:
            menu.update()
            menu.draw()
        elif state == game_states.GAME:
            game.update()
            game.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()