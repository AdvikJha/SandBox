import pygame
import numpy as np
import random
import sys

pygame.init()

screen = pygame.display.set_mode((1200, 750))
clock = pygame.time.Clock()

running = True

element_colors = [
    [(221, 182, 108), (232, 194, 122), (201, 160, 99)] #Sand
]

elements_on_screen = np.full((50, 120), None, dtype=object)
colors_on_screen = np.full((50, 120), None, dtype=object)

gravity_speed = 20
gravity_elements = [0]
gravity_timer = 0

mouse_size = 1
selected_element = 0

mouse_x, mouse_y = pygame.mouse.get_pos()
mouse_x = max(0, mouse_x)
mouse_x = min(mouse_x, 1190)
plot_x = round(mouse_x/ 10)*10-10*mouse_size
plot_y = round(mouse_y/ 10)*10-10*mouse_size  

while running:
    dt = clock.tick(60) / 1000
    gravity_timer += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                if plot_y < 500 and mouse_size < 49:
                    mouse_size += 2
            elif event.y < 0:
                if plot_y < 500 and mouse_size > 1:
                    mouse_size -= 2

    screen.fill((0, 0, 0))

    #Menu
    pygame.draw.rect(screen, (80, 80, 80), (0, 500, 1200, 250))
    pygame.draw.line(screen, (128, 128, 128), (0, 550), (1200, 550), 2)

    #Mouse Settings
    mouse_x, mouse_y = pygame.mouse.get_pos()
    mouse_x = max(10*mouse_size, mouse_x)
    mouse_x = min(mouse_x, 1200)
    plot_x = round(mouse_x/ 10)*10-10*mouse_size
    plot_y = round(mouse_y/ 10)*10-10*mouse_size   

    #Mouse Click
    if pygame.mouse.get_pressed()[0]:
        if plot_y < 500:
            for render_row in range(mouse_size):
                for render_column in range(mouse_size):
                    target_y = plot_y//10 + render_column
                    target_x = plot_x//10 + render_row

                    if 0 <= target_y < 50 and 0 <= target_x < 120:
                        if elements_on_screen[target_y][target_x] is None:
                            elements_on_screen[target_y][target_x] = selected_element
                            colors_on_screen[target_y][target_x] = element_colors[selected_element][random.randrange(3)]
                            
    #Gravity
    if gravity_timer >= 1 / gravity_speed:
        gravity_timer = 0

        for y in range(48, -1, -1):
            for x in range(120):
                element = elements_on_screen[y][x]
                if element in gravity_elements:
                    if elements_on_screen[y + 1][x] is None:
                        elements_on_screen[y + 1][x] = element
                        elements_on_screen[y][x] = None

                        colors_on_screen[y + 1][x] = colors_on_screen[y][x]
                        colors_on_screen[y][x] = None
                    else:
                        left_empty = x > 0 and elements_on_screen[y + 1][x - 1] is None
                        right_empty = x < 119 and elements_on_screen[y + 1][x + 1] is None

                        if left_empty and right_empty:
                            if random.random() < 0.5:
                                target_x = x - 1
                            else:
                                target_x = x + 1
                        elif left_empty:
                            target_x = x - 1
                        elif right_empty:
                            target_x = x + 1
                        else:
                            target_x = None

                        if target_x is not None:
                            elements_on_screen[y + 1][target_x] = element
                            elements_on_screen[y][x] = None

                            colors_on_screen[y + 1][target_x] = colors_on_screen[y][x]
                            colors_on_screen[y][x] = None

    #Render Elements
    for y, row in enumerate(elements_on_screen):
        for x, element in enumerate(row):
            if element is not None:
                if element == 0:
                    pygame.draw.rect(screen, colors_on_screen[y][x], (x * 10, y * 10, 10, 10))

    #Draw Mouse
    if plot_y < 510-mouse_size*10:
        pygame.draw.rect(screen, (128, 128, 128), (plot_x, plot_y, 10*mouse_size, 10*mouse_size), 2)

    pygame.display.flip()

pygame.quit()
sys.exit()
