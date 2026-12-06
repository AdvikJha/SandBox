import pygame
import numpy as np
import random
import sys

pygame.init()

screen = pygame.display.set_mode((1200, 750))
clock = pygame.time.Clock()

running = True

font = pygame.font.SysFont(None, 30)

element_colors = [
    [(221, 182, 108), (232, 194, 122), (201, 160, 99)], #Sand
    [(38, 96, 154), (40, 98, 156), (36, 94, 152)], #Water
    [(165, 125, 75), (172, 132, 82), (160, 120, 72)] #Wet Sand
]

element_densities = [
    2.5,  # Sand
    1.0,  # Water
    2.5   # Wet Sand
]

reactions = {
    (0, 1): (2, 1) #Sand + Water = Wet Sand
}

def react(y1, x1, y2, x2):
    element1 = elements_on_screen[y1][x1]
    element2 = elements_on_screen[y2][x2]

    reaction = reactions.get((element1, element2))

    if reaction is None:
        reaction = reactions.get((element2, element1))

        if reaction is not None:
            reaction = reaction[::-1]

    if reaction is None:
        return False

    new_element1, new_element2 = reaction

    elements_on_screen[y1][x1] = new_element1
    colors_on_screen[y1][x1] = (
        random.choice(element_colors[new_element1])
        if new_element1 is not None else None
    )

    elements_on_screen[y2][x2] = new_element2
    colors_on_screen[y2][x2] = (
        random.choice(element_colors[new_element2])
        if new_element2 is not None else None
    )

    return True

elements_on_screen = np.full((50, 120), None, dtype=object)
colors_on_screen = np.full((50, 120), None, dtype=object)

gravity_speed = 20
gravity_elements = [0, 2]
fluid_elements = [1]
gravity_timer = 0
gravity_liquid_timer = 0

flow_resistance = 0.7
mix_rate = 0.05

mouse_size = 1
selected_element = 2
category = 0

mouse_x, mouse_y = pygame.mouse.get_pos()
mouse_x = max(0, mouse_x)
mouse_x = min(mouse_x, 1190)
plot_x = round(mouse_x/ 10)*10-10*mouse_size
plot_y = round(mouse_y/ 10)*10-10*mouse_size  

while running:
    dt = clock.tick(60) / 1000
    gravity_timer += dt
    gravity_liquid_timer += dt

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
    pygame.draw.line(screen, (128, 128, 128), (0, 592), (1200, 592), 2)

    #Category Menu
    land_button = pygame.Rect(10, 560, 80, 25)
    pygame.draw.rect(screen, (221, 182, 108), land_button)
    land_text = font.render("LAND", True, (255, 255, 255))
    screen.blit(land_text, (20, 565))
    liquid_button = pygame.Rect(100, 560, 80, 25)
    pygame.draw.rect(screen, (36, 94, 152), liquid_button)
    liquid_text = font.render("LIQUID", True, (255, 255, 255))
    screen.blit(liquid_text, (105, 565))

    #Land Menu
    if category == 0:
        sand_button = pygame.Rect(10, 600, 80, 25)
        pygame.draw.rect(screen, (221, 182, 108), sand_button)
        sand_text = font.render("SAND", True, (255, 255, 255))
        screen.blit(sand_text, (20, 605))
        wet_sand_button = pygame.Rect(100, 600, 120, 25)
        pygame.draw.rect(screen, (172, 132, 82), wet_sand_button)
        wet_sand_text = font.render("WET SAND", True, (255, 255, 255))
        screen.blit(wet_sand_text, (105, 605))

    #Liquid Menu
    if category == 1:
        water_button = pygame.Rect(10, 600, 90, 25)
        pygame.draw.rect(screen, (36, 94, 152), water_button)
        water_text = font.render("WATER", True, (255, 255, 255))
        screen.blit(water_text, (20, 605))

    #Button Click
    if event.type == pygame.MOUSEBUTTONDOWN:
        if land_button.collidepoint(event.pos):
            category = 0
        elif liquid_button.collidepoint(event.pos):
            category = 1
        elif category == 0: 
            if sand_button.collidepoint(event.pos):
                selected_element = 0
            elif wet_sand_button.collidepoint(event.pos):
                selected_element = 2
        elif category == 1: 
            if water_button.collidepoint(event.pos):
                selected_element = 1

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
                            
    #Particle Gravity
    if gravity_timer >= 1 / gravity_speed:
        gravity_timer = 0

        for y in range(48, -1, -1):
            for x in range(120):
                element = elements_on_screen[y][x]

                if element in gravity_elements:
                    below_element = elements_on_screen[y + 1][x]

                    if below_element is None:
                        # Normal downward movement
                        elements_on_screen[y + 1][x] = element
                        elements_on_screen[y][x] = None

                        colors_on_screen[y + 1][x] = colors_on_screen[y][x]
                        colors_on_screen[y][x] = None

                    elif element_densities[element] > element_densities[below_element]:
                        # Sink through less-dense particle
                        elements_on_screen[y + 1][x] = element
                        elements_on_screen[y][x] = below_element

                        colors_on_screen[y + 1][x], colors_on_screen[y][x] = (
                            colors_on_screen[y][x],
                            colors_on_screen[y + 1][x]
                        )
                    else:
                        left_element = elements_on_screen[y + 1][x - 1] if x > 0 else None
                        right_element = elements_on_screen[y + 1][x + 1] if x < 119 else None

                        left_available = (
                            x > 0 and (
                                left_element is None or
                                element_densities[element] > element_densities[left_element]
                            )
                        )

                        right_available = (
                            x < 119 and (
                                right_element is None or
                                element_densities[element] > element_densities[right_element]
                            )
                        )

                        if left_available and right_available:
                            target_x = x - 1 if random.random() < 0.5 else x + 1
                        elif left_available:
                            target_x = x - 1
                        elif right_available:
                            target_x = x + 1
                        else:
                            target_x = None

                        if target_x is not None:
                            target_element = elements_on_screen[y + 1][target_x]
                            target_color = colors_on_screen[y + 1][target_x]

                            elements_on_screen[y + 1][target_x] = element
                            colors_on_screen[y + 1][target_x] = colors_on_screen[y][x]

                            if target_element is None:
                                elements_on_screen[y][x] = None
                                colors_on_screen[y][x] = None
                            else:
                                elements_on_screen[y][x] = target_element
                                colors_on_screen[y][x] = target_color
                
                    neighbor_offsets = [
                        (-1, 0),  # Up
                        (1, 0),   # Down
                        (0, -1),  # Left
                        (0, 1)    # Right
                    ]

                    #Reactions
                    for dy, dx in neighbor_offsets:
                        ny = y + dy
                        nx = x + dx

                        if 0 <= ny < 50 and 0 <= nx < 120:
                            neighbor = elements_on_screen[ny][nx]

                            if neighbor is not None:
                                react(y, x, ny, nx)


    #Fluids Gravity
    if gravity_liquid_timer >= 1 / gravity_speed:
        gravity_liquid_timer = 0

        for y in range(48, -1, -1):
            for x in range(120):
                element = elements_on_screen[y][x]

                if element in fluid_elements:
                    if elements_on_screen[y + 1][x] is None:
                        elements_on_screen[y + 1][x] = element
                        elements_on_screen[y][x] = None

                        colors_on_screen[y + 1][x] = colors_on_screen[y][x]
                        colors_on_screen[y][x] = None

                    else:
                        left_empty = x > 0 and elements_on_screen[y][x - 1] is None
                        right_empty = x < 119 and elements_on_screen[y][x + 1] is None

                        if (left_empty or right_empty) and random.random() < flow_resistance:
                            if left_empty and right_empty:
                                if random.random() < 0.5:
                                    target_x = x - 1
                                else:
                                    target_x = x + 1
                            elif left_empty:
                                target_x = x - 1
                            else:
                                target_x = x + 1

                            elements_on_screen[y][target_x] = element
                            elements_on_screen[y][x] = None

                            colors_on_screen[y][target_x] = colors_on_screen[y][x]
                            colors_on_screen[y][x] = None

                    #Liquid Mixing
                    if elements_on_screen[y][x] in fluid_elements:
                        if y < 49:
                            if elements_on_screen[y + 1][x] in fluid_elements:
                                if random.random() < mix_rate:
                                    colors_on_screen[y][x], colors_on_screen[y + 1][x] = colors_on_screen[y + 1][x], colors_on_screen[y][x]

                        if x < 119:
                            if elements_on_screen[y][x + 1] in fluid_elements:
                                if random.random() < mix_rate:
                                    colors_on_screen[y][x], colors_on_screen[y][x + 1] = colors_on_screen[y][x + 1], colors_on_screen[y][x]

    #Render Elements
    for y, row in enumerate(elements_on_screen):
        for x, element in enumerate(row):
            if element is not None:
                pygame.draw.rect(screen, colors_on_screen[y][x], (x * 10, y * 10, 10, 10))

    #Draw Mouse
    if plot_y < 510-mouse_size*10:
        pygame.draw.rect(screen, (128, 128, 128), (plot_x, plot_y, 10*mouse_size, 10*mouse_size), 2)

    pygame.display.flip()

pygame.quit()
sys.exit()
