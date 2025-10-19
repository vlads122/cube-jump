import pygame
from Settings import *

def show_main_menu(screen, width, height, game_func):
    font = pygame.font.SysFont("Arial", 50)
    running = True
    while running:
        screen.fill(WHITE)
        start_text = font.render("Start", True, RED)
        exit_text = font.render("Exit", True, RED)
        screen.blit(start_text, (width//2 - start_text.get_width()//2, height//2 - 60))
        screen.blit(exit_text, (width//2 - exit_text.get_width()//2, height//2 + 20))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    game_func(screen, width, height)
                elif event.key == pygame.K_ESCAPE:
                    running = False
