import pygame as pg
import numpy as np
import time

from pygame.locals import *
from setup import *

screen = pg.display.set_mode((WIDTH, HEIGHT))
clock = pg.time.Clock()

# i think i understood it, or at lest that is what i think so
# source

camera = PerspectiveCamera()
# camera = OrthogonalCamera(orthogonal_bounds = OrthogonalBounds(
#     near = 10, 
#     far = 20,
#     top = 17.32, bottom = -17.32,
#     left = -17.32, right = 17.32
# )
# )

cube_vertices: np.ndarray = np.array([
    [-2.5, -2.5, -2.5, 1],
    [ 2.5, -2.5, -2.5, 1],
    [ 2.5,  2.5, -2.5, 1],
    [-2.5,  2.5, -2.5, 1],
    [-2.5, -2.5,  2.5, 1],
    [ 2.5, -2.5,  2.5, 1],
    [ 2.5,  2.5,  2.5, 1],
    [-2.5,  2.5,  2.5, 1]
], dtype = np.float64)


running = True
prevTime = time.time()

while running:
    dt = time.time() - prevTime
    prevTime = time.time()
    
    for event in pg.event.get():
        if event.type == QUIT:
            running = False
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                running = False

    camera.getKeyInput(dt)
    camera.getMouseInput(dt)

    for vertex in cube_vertices:
        camera.Projecting(screen, vertex)

    clock.tick(FPS)
    pg.display.update()
    pg.display.set_caption(f"{1 // dt}")
    screen.fill((0, 0, 0))