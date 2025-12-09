import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# Sphere parameters
radius = 10
stacks = 30
slices = 60

pygame.init()
display = (800, 600)
pygame.display.set_mode(display, DOUBLEBUF | OPENGL)

# Basic OpenGL setup
glEnable(GL_DEPTH_TEST)
glShadeModel(GL_SMOOTH)
glClearColor(0, 0, 0, 1)
glEnable(GL_TEXTURE_2D)


# Simple light so the sphere is visible
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glLightfv(GL_LIGHT0, GL_POSITION, (1, 1, 1, 0))
glLightfv(GL_LIGHT0, GL_DIFFUSE, (1, 1, 1, 1))

glEnable(GL_COLOR_MATERIAL)
glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

# Perspective
glMatrixMode(GL_PROJECTION)
glLoadIdentity()
gluPerspective(45, display[0] / display[1], 0.1, 200.0)

glMatrixMode(GL_MODELVIEW)
glLoadIdentity()

clock = pygame.time.Clock()
rotation = 0
running = True


def draw_sphere():
    glBindTexture(GL_TEXTURE_2D, earth_texture)

    for i in range(stacks):
        theta1 = i * math.pi / stacks
        theta2 = (i + 1) * math.pi / stacks

        glBegin(GL_TRIANGLE_STRIP)

        for j in range(slices + 1):
            phi = j * 2 * math.pi / slices

            # Texture coordinaten
            u = j / slices
            v1 = i / stacks
            v2 = (i + 1) / stacks

            # Punt 1
            x1 = radius * math.sin(theta1) * math.cos(phi)
            y1 = radius * math.sin(theta1) * math.sin(phi)
            z1 = radius * math.cos(theta1)

            # Punt 2
            x2 = radius * math.sin(theta2) * math.cos(phi)
            y2 = radius * math.sin(theta2) * math.sin(phi)
            z2 = radius * math.cos(theta2)

            # Normals + texture coords + vertices
            glNormal3f(x1/radius, y1/radius, z1/radius)
            glTexCoord2f(u, v1)
            glVertex3f(x1, y1, z1)

            glNormal3f(x2/radius, y2/radius, z2/radius)
            glTexCoord2f(u, v2)
            glVertex3f(x2, y2, z2)

        glEnd()


def load_texture(path):
    texture_surface = pygame.image.load(path)
    texture_data = pygame.image.tostring(texture_surface, "RGB", True)

    width = texture_surface.get_width()
    height = texture_surface.get_height()

    texID = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texID)

    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height,
                 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texID

earth_texture = load_texture("earth.png")

while running:
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    glTranslatef(0, 0, -40)

    rotation += 1
    glRotatef(rotation, 0, 1, 0)

    draw_sphere()
    pygame.display.flip()
    clock.tick(60)


pygame.quit()
