import pygame
from Settings import *
from MainMenu import show_main_menu
from Game import game

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Cube Jump")

show_main_menu(screen, WIDTH, HEIGHT, game)

pygame.quit()
