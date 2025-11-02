import pygame
import sys
from minesweeper import Minesweeper, MinesweeperAI

# Couleurs
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (200, 200, 200)
RED = (255, 0, 0)
DARKGREY = (150, 150, 150)

# Taille de la fenêtre et de la grille
WIDTH = 800
HEIGHT = 600
CELL_SIZE = 50
MARGIN = 5
BOARD_POS = (75, 75)

def draw_text(surface, text, size, color, x, y, center=True):
    font = pygame.font.SysFont("arial", size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Minesweeper AI - CS50")

    game = Minesweeper()
    ai = MinesweeperAI(game.height, game.width)
    revealed = set()
    flags = set()
    game_over = False
    won = False

    clock = pygame.time.Clock()

    def reset_game():
        nonlocal game, ai, revealed, flags, game_over, won
        game = Minesweeper()
        ai = MinesweeperAI(game.height, game.width)
        revealed = set()
        flags = set()
        game_over = False
        won = False

    def ai_move():
        nonlocal game_over, won
        move = ai.make_safe_move()
        if move is None:
            move = ai.make_random_move()
            if move is None:
                # Pas de mouvement possible
                if game.mines_found == game.mines:
                    won = True
                else:
                    game_over = True
                return
        if move in game.mines:
            game_over = True
            return
        ai.add_knowledge(move, game.nearby_mines(move))
        revealed.add(move)

    while True:
        clock.tick(30)
        screen.fill(BLACK)

        # Dessiner la grille
        for i in range(game.height):
            for j in range(game.width):
                rect_x = BOARD_POS[0] + j * (CELL_SIZE + MARGIN)
                rect_y = BOARD_POS[1] + i * (CELL_SIZE + MARGIN)
                rect = pygame.Rect(rect_x, rect_y, CELL_SIZE, CELL_SIZE)

                if (i, j) in revealed:
                    pygame.draw.rect(screen, GREY, rect)
                    count = game.nearby_mines((i, j))
                    if count > 0:
                        draw_text(screen, str(count), 24, BLACK, rect.centerx, rect.centery)
                else:
                    pygame.draw.rect(screen, DARKGREY, rect)

                if (i, j) in flags:
                    draw_text(screen, "⚑", 24, RED, rect.centerx, rect.centery)

        # Boutons
        ai_button = pygame.Rect(550, 150, 150, 50)
        reset_button = pygame.Rect(550, 250, 150, 50)
        pygame.draw.rect(screen, WHITE, ai_button)
        pygame.draw.rect(screen, WHITE, reset_button)

        draw_text(screen, "AI Move", 24, BLACK, ai_button.centerx, ai_button.centery)
        draw_text(screen, "Reset", 24, BLACK, reset_button.centerx, reset_button.centery)

        # Statut du jeu
        if won:
            draw_text(screen, "Won!", 36, WHITE, 625, 400)
        elif game_over:
            draw_text(screen, "Game Over!", 36, RED, 625, 400)
        else:
            draw_text(screen, "Playing...", 30, WHITE, 625, 400)

        pygame.display.flip()

        # Événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if ai_button.collidepoint(mouse_pos) and not (won or game_over):
                    ai_move()
                elif reset_button.collidepoint(mouse_pos):
                    reset_game()
                else:
                    # Clic sur la grille
                    for i in range(game.height):
                        for j in range(game.width):
                            rect_x = BOARD_POS[0] + j * (CELL_SIZE + MARGIN)
                            rect_y = BOARD_POS[1] + i * (CELL_SIZE + MARGIN)
                            rect = pygame.Rect(rect_x, rect_y, CELL_SIZE, CELL_SIZE)
                            if rect.collidepoint(mouse_pos):
                                if event.button == 1:  # clic gauche
                                    if (i, j) not in revealed and (i, j) not in flags:
                                        if (i, j) in game.mines:
                                            game_over = True
                                        else:
                                            revealed.add((i, j))
                                            ai.add_knowledge((i, j), game.nearby_mines((i, j)))
                                elif event.button == 3:  # clic droit pour drapeau
                                    if (i, j) not in flags:
                                        flags.add((i, j))
                                        ai.mark_mine((i, j))
                                    else:
                                        flags.remove((i, j))

if __name__ == "__main__":
    main()
