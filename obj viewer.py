import pygame
import math
import sys
import tkinter as tk
from tkinter import filedialog

WIDTH = 1000
HEIGHT = 700

LIGHT_DIR = [0, 0, -1]



def pickobj():

    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)

    filename = filedialog.askopenfilename(
        
        title="Select OBJ file",
        filetypes=[("OBJ files", "*.obj")]
    )

    root.destroy()

    if not filename:
        sys.exit()

    return filename


def normalize(v):
    length = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
    if length == 0:
        
        return [0,0,0]
    
    
    return [v[0]/length, v[1]/length, v[2]/length]


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def subtract(a, b):
    return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]


def cross(a, b):
    return [
        a[1]*b[2] - a[2]*b[1],
        
        a[2]*b[0] - a[0]*b[2],
        a[0]*b[1] - a[1]*b[0]
    ]





def load(filename):

    vertices = []
    faces = []

    with open(filename, "r") as f:

        for line in f:

            if line.startswith("v "):
                parts = line.split()
                vertices.append([
                    float(parts[1]),
                    float(parts[2]),
                    float(parts[3])
                ])

            elif line.startswith("f "):
                parts = line.split()
                face = []

                for part in parts[1:]:
                    index = part.split("/")[0]
                    face.append(int(index) - 1)

                if len(face) >= 3:
                    faces.append(face[:3])

    return vertices, faces


def rotateX(v, angle):

    x, y, z = v

    cos = math.cos(angle)
    sin = math.sin(angle)

    return [
        x,
        y*cos - z*sin,
        y*sin + z*cos
    ]


def rotateY(v, angle):

    x, y, z = v

    cos = math.cos(angle)
    sin = math.sin(angle)

    return [
        x*cos + z*sin,
        y,
        -x*sin + z*cos
    ]



def project(v, zoom, offsetX, offsetY):

    x, y, z = v

    z += zoom

    if z <= 0:
        z = 0.001

    f = 500 / z

    px = x * f + WIDTH / 2 + offsetX
    py = -y * f + HEIGHT / 2 + offsetY

    return [px, py, z]



obj_path = pickobj()

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("OBJ Viewer")

clock = pygame.time.Clock()

vertices, faces = load(obj_path)



rotX_angle = 0
rotY_angle = 0

offsetX = 0
offsetY = 0

zoom = 5



rotating = False
moving = False

last_mouse = (0, 0)



while True:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                rotating = True

            elif event.button == 3:
                moving = True

            elif event.button == 4:
                zoom -= 0.5

            elif event.button == 5:
                zoom += 0.5

            last_mouse = pygame.mouse.get_pos()

        elif event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:
                rotating = False

            elif event.button == 3:
                moving = False

        elif event.type == pygame.MOUSEMOTION:

            mx, my = pygame.mouse.get_pos()

            dx = mx - last_mouse[0]
            dy = my - last_mouse[1]

            if rotating:
                rotY_angle += dx * 0.01
                rotX_angle += dy * 0.01

            if moving:
                offsetX += dx
                offsetY += dy

            last_mouse = (mx, my)


    screen.fill((0,0,0))

    transformed = []

    for v in vertices:

        rv = rotateY(v, rotY_angle)
        rv = rotateX(rv, rotX_angle)

        transformed.append(rv)


    triangles = []

    for face in faces:

      
      
        v1 = transformed[face[0]]
        v2 = transformed[face[1]]
        
        v3 = transformed[face[2]]

        edge1 = subtract(v2, v1)
        edge2 = subtract(v3, v1)

        normal = normalize(cross(edge1, edge2))

        brightness = dot(normal, normalize(LIGHT_DIR))

        if brightness <= 0:
            continue

        shade = int(brightness * 255)

      
      
        p1 = project(v1, zoom, offsetX, offsetY)
       
        p2 = project(v2, zoom, offsetX, offsetY)
     
     
        p3 = project(v3, zoom, offsetX, offsetY)

        avg_z = (p1[2] + p2[2] + p3[2]) / 3

        triangles.append((avg_z, shade, p1, p2, p3))


    triangles.sort(reverse=True, key=lambda t: t[0])


    for tri in triangles:

        shade = tri[1]

        color = (shade, shade, shade)

        pygame.draw.polygon(
            screen,
            color,
     
            [
                tri[2][:2],
        
                tri[3][:2],
                tri[4][:2]
            ]
        )


    pygame.display.flip()
    clock.tick(60)