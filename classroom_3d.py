import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math

def perspective(fovy, aspect, z_near, z_far):
    """Manual implementation of gluPerspective for headless environments"""
    f = 1.0 / np.tan(np.radians(fovy) / 2.0)
    matrix = np.array([
        [f/aspect, 0, 0, 0],
        [0, f, 0, 0],
        [0, 0, (z_far+z_near)/(z_near-z_far), (2*z_far*z_near)/(z_near-z_far)],
        [0, 0, -1, 0]
    ], dtype=np.float32)
    glMultMatrixf(matrix.T)

def look_at(eye_x, eye_y, eye_z, center_x, center_y, center_z, up_x, up_y, up_z):
    """Manual implementation of gluLookAt for headless environments"""
    f = np.array([center_x - eye_x, center_y - eye_y, center_z - eye_z])
    f = f / np.linalg.norm(f)
    
    up = np.array([up_x, up_y, up_z])
    s = np.cross(f, up)
    s = s / np.linalg.norm(s)
    
    u = np.cross(s, f)
    
    matrix = np.array([
        [s[0], s[1], s[2], -np.dot(s, [eye_x, eye_y, eye_z])],
        [u[0], u[1], u[2], -np.dot(u, [eye_x, eye_y, eye_z])],
        [-f[0], -f[1], -f[2], np.dot(f, [eye_x, eye_y, eye_z])],
        [0, 0, 0, 1]
    ], dtype=np.float32)
    glMultMatrixf(matrix.T)

class Camera:
    def __init__(self):
        self.angle_x = 20.0
        self.angle_y = 45.0
        self.distance = 30.0
        self.target = [0, 0, 0]
        
    def apply_projection(self):
        glLoadIdentity()
        
        viewport = glGetIntegerv(GL_VIEWPORT)
        aspect_ratio = viewport[2] / viewport[3] if viewport[3] != 0 else 1.0
        
        perspective(45, aspect_ratio, 0.1, 100.0)
    
    def apply_view(self):
        glLoadIdentity()
        
        eye_x = self.target[0] + self.distance * math.cos(math.radians(self.angle_x)) * math.cos(math.radians(self.angle_y))
        eye_y = self.target[1] + self.distance * math.sin(math.radians(self.angle_x))
        eye_z = self.target[2] + self.distance * math.cos(math.radians(self.angle_x)) * math.sin(math.radians(self.angle_y))
        
        # Adjust up vector when looking straight up or down to avoid gimbal lock
        if abs(self.angle_x) > 85:
            up_x = -math.sin(math.radians(self.angle_y))
            up_y = 0
            up_z = math.cos(math.radians(self.angle_y))
            look_at(eye_x, eye_y, eye_z,
                    self.target[0], self.target[1], self.target[2],
                    up_x, up_y, up_z)
        else:
            look_at(eye_x, eye_y, eye_z,
                    self.target[0], self.target[1], self.target[2],
                    0, 1, 0)

def draw_cube(width, height, depth, color):
    glColor3fv(color)
    vertices = [
        [-width/2, -height/2, -depth/2],
        [width/2, -height/2, -depth/2],
        [width/2, height/2, -depth/2],
        [-width/2, height/2, -depth/2],
        [-width/2, -height/2, depth/2],
        [width/2, -height/2, depth/2],
        [width/2, height/2, depth/2],
        [-width/2, height/2, depth/2]
    ]
    
    edges = [
        (0,1), (1,2), (2,3), (3,0),
        (4,5), (5,6), (6,7), (7,4),
        (0,4), (1,5), (2,6), (3,7)
    ]
    
    faces = [
        (0,1,2,3), (4,5,6,7),
        (0,1,5,4), (2,3,7,6),
        (0,3,7,4), (1,2,6,5)
    ]
    
    glBegin(GL_QUADS)
    for face in faces:
        for vertex in face:
            glVertex3fv(vertices[vertex])
    glEnd()
    
    glColor3f(0.2, 0.2, 0.2)
    glLineWidth(1)
    glBegin(GL_LINES)
    for edge in edges:
        for vertex in edge:
            glVertex3fv(vertices[vertex])
    glEnd()

def draw_desk(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Desktop
    glPushMatrix()
    glTranslatef(0, 0.75, 0)
    draw_cube(1.2, 0.05, 0.8, (0.7, 0.5, 0.3))
    glPopMatrix()
    
    # Legs
    leg_positions = [
        (-0.5, 0.35, -0.35),
        (0.5, 0.35, -0.35),
        (-0.5, 0.35, 0.35),
        (0.5, 0.35, 0.35)
    ]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cube(0.05, 0.7, 0.05, (0.5, 0.4, 0.2))
        glPopMatrix()
    
    glPopMatrix()

def draw_chair(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Seat
    glPushMatrix()
    glTranslatef(0, 0.45, 0)
    draw_cube(0.5, 0.05, 0.5, (0.6, 0.4, 0.2))
    glPopMatrix()
    
    # Backrest
    glPushMatrix()
    glTranslatef(0, 0.75, -0.22)
    draw_cube(0.5, 0.6, 0.06, (0.6, 0.4, 0.2))
    glPopMatrix()
    
    # Legs
    leg_positions = [
        (-0.2, 0.2, -0.2),
        (0.2, 0.2, -0.2),
        (-0.2, 0.2, 0.2),
        (0.2, 0.2, 0.2)
    ]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cube(0.05, 0.4, 0.05, (0.5, 0.3, 0.1))
        glPopMatrix()
    
    glPopMatrix()

def draw_teacher_desk(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Desktop
    glPushMatrix()
    glTranslatef(0, 0.8, 0)
    draw_cube(2.5, 0.08, 1.2, (0.6, 0.45, 0.25))
    glPopMatrix()
    
    # Legs
    leg_positions = [
        (-1.1, 0.4, -0.5),
        (1.1, 0.4, -0.5),
        (-1.1, 0.4, 0.5),
        (1.1, 0.4, 0.5)
    ]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cube(0.08, 0.8, 0.08, (0.5, 0.35, 0.2))
        glPopMatrix()
    
    # Drawers
    glPushMatrix()
    glTranslatef(0.8, 0.5, -0.5)
    draw_cube(0.6, 0.4, 0.5, (0.55, 0.4, 0.22))
    glPopMatrix()
    
    glPopMatrix()

def draw_chalkboard(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Board
    glPushMatrix()
    draw_cube(4.0, 2.0, 0.1, (0.2, 0.4, 0.2))
    glPopMatrix()
    
    # Frame
    glColor3f(0.5, 0.35, 0.2)
    glLineWidth(4)
    glBegin(GL_LINE_LOOP)
    glVertex3f(-2.05, -1.05, 0.06)
    glVertex3f(2.05, -1.05, 0.06)
    glVertex3f(2.05, 1.05, 0.06)
    glVertex3f(-2.05, 1.05, 0.06)
    glEnd()
    
    glPopMatrix()

def draw_bookshelf(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Back panel
    glPushMatrix()
    draw_cube(1.5, 2.5, 0.1, (0.6, 0.4, 0.2))
    glPopMatrix()
    
    # Shelves
    for shelf_y in [-1.0, -0.3, 0.4, 1.1]:
        glPushMatrix()
        glTranslatef(0, shelf_y, 0.15)
        draw_cube(1.4, 0.05, 0.4, (0.65, 0.45, 0.25))
        glPopMatrix()
    
    # Books (simple colored rectangles)
    book_colors = [
        (0.8, 0.2, 0.2), (0.2, 0.3, 0.8), (0.3, 0.6, 0.3),
        (0.7, 0.5, 0.2), (0.5, 0.2, 0.5), (0.2, 0.6, 0.6)
    ]
    
    shelf_heights = [-0.75, -0.05, 0.65]
    for shelf_height in shelf_heights:
        for i, color in enumerate(book_colors[:4]):
            glPushMatrix()
            glTranslatef(-0.5 + i*0.3, shelf_height, 0.25)
            draw_cube(0.15, 0.4, 0.3, color)
            glPopMatrix()
    
    glPopMatrix()

def draw_bulletin_board(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Board
    draw_cube(1.5, 1.2, 0.05, (0.3, 0.4, 0.6))
    
    # Papers (simple rectangles)
    paper_positions = [
        (-0.4, 0.3), (0.2, 0.4), (-0.3, -0.2), (0.3, -0.3)
    ]
    for px, py in paper_positions:
        glPushMatrix()
        glTranslatef(px, py, 0.03)
        draw_cube(0.3, 0.35, 0.01, (0.95, 0.95, 0.9))
        glPopMatrix()
    
    glPopMatrix()

def draw_window(x, y, z, width, height):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Window frame
    glColor3f(0.9, 0.9, 0.9)
    glLineWidth(5)
    glBegin(GL_LINE_LOOP)
    glVertex3f(-width/2, -height/2, 0)
    glVertex3f(width/2, -height/2, 0)
    glVertex3f(width/2, height/2, 0)
    glVertex3f(-width/2, height/2, 0)
    glEnd()
    
    # Glass panes with transparency
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.7, 0.85, 0.95, 0.3)
    
    glBegin(GL_QUADS)
    glVertex3f(-width/2, -height/2, 0)
    glVertex3f(width/2, -height/2, 0)
    glVertex3f(width/2, height/2, 0)
    glVertex3f(-width/2, height/2, 0)
    glEnd()
    
    glDisable(GL_BLEND)
    
    # Window divider
    glColor3f(0.9, 0.9, 0.9)
    glLineWidth(3)
    glBegin(GL_LINES)
    glVertex3f(0, -height/2, 0)
    glVertex3f(0, height/2, 0)
    glVertex3f(-width/2, 0, 0)
    glVertex3f(width/2, 0, 0)
    glEnd()
    
    glPopMatrix()

def draw_curtain(x, y, z, height):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.95, 0.95, 0.98, 0.6)
    
    # Wavy curtain effect
    glBegin(GL_QUAD_STRIP)
    for i in range(15):
        u = i / 14.0
        wave = 0.15 * math.sin(u * math.pi * 3)
        glVertex3f(wave, height/2 - u*height, 0)
        glVertex3f(wave + 0.3, height/2 - u*height, 0)
    glEnd()
    
    glDisable(GL_BLEND)
    glPopMatrix()

def draw_floor():
    glColor3f(0.85, 0.8, 0.75)
    glBegin(GL_QUADS)
    glVertex3f(-15, 0, -12)
    glVertex3f(15, 0, -12)
    glVertex3f(15, 0, 12)
    glVertex3f(-15, 0, 12)
    glEnd()
    
    # Floor tiles
    glColor3f(0.7, 0.65, 0.6)
    glLineWidth(1)
    glBegin(GL_LINES)
    for i in range(-15, 16, 1):
        glVertex3f(i, 0.01, -12)
        glVertex3f(i, 0.01, 12)
        glVertex3f(-15, 0.01, i)
        glVertex3f(15, 0.01, i)
    glEnd()

def draw_walls():
    # Back wall
    glColor3f(0.92, 0.9, 0.88)
    glBegin(GL_QUADS)
    glVertex3f(-15, 0, -12)
    glVertex3f(15, 0, -12)
    glVertex3f(15, 6, -12)
    glVertex3f(-15, 6, -12)
    glEnd()
    
    # Left wall removed for open view
    # glColor3f(0.93, 0.91, 0.89)
    # glBegin(GL_QUADS)
    # glVertex3f(-15, 0, -12)
    # glVertex3f(-15, 0, 12)
    # glVertex3f(-15, 6, 12)
    # glVertex3f(-15, 6, -12)
    # glEnd()
    
    # Right wall
    glColor3f(0.93, 0.91, 0.89)
    glBegin(GL_QUADS)
    glVertex3f(15, 0, -12)
    glVertex3f(15, 0, 12)
    glVertex3f(15, 6, 12)
    glVertex3f(15, 6, -12)
    glEnd()

def draw_ceiling():
    glColor3f(0.98, 0.98, 0.96)
    glBegin(GL_QUADS)
    glVertex3f(-15, 6, -12)
    glVertex3f(15, 6, -12)
    glVertex3f(15, 6, 12)
    glVertex3f(-15, 6, 12)
    glEnd()

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    
    # Ambient light
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.6, 0.6, 0.6, 1.0])
    glLightfv(GL_LIGHT0, GL_POSITION, [0, 5, 0, 1.0])
    
    # Window light (directional, simulating sunlight)
    glLightfv(GL_LIGHT1, GL_AMBIENT, [0.2, 0.2, 0.15, 1.0])
    glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.8, 0.8, 0.7, 1.0])
    glLightfv(GL_LIGHT1, GL_SPECULAR, [1.0, 1.0, 0.9, 1.0])
    glLightfv(GL_LIGHT1, GL_POSITION, [-1, 0.7, 0.5, 0.0])

def draw_classroom():
    draw_floor()
    draw_walls()
    # draw_ceiling()  # Ceiling removed for better top-down view
    
    # Teacher's desk at the front
    draw_teacher_desk(0, 0, -9)
    
    # Chalkboard behind teacher's desk
    draw_chalkboard(0, 3, -11.9)
    
    # Bookshelf on the left side of the chalkboard
    draw_bookshelf(-4, 2.3, -11)
    
    # Bulletin board on the right side wall
    draw_bulletin_board(13, 3, -3)
    
    # Windows removed with left wall
    # window_positions = [
    #     (-14.9, 3.5, -6),
    #     (-14.9, 3.5, 0),
    #     (-14.9, 3.5, 6)
    # ]
    # for wx, wy, wz in window_positions:
    #     draw_window(wx, wy, wz, 3, 3)
    #     
    #     # Curtains for each window
    #     draw_curtain(wx - 0.05, wy + 1.5, wz - 1.3, 3.5)
    #     draw_curtain(wx - 0.05, wy + 1.5, wz + 1.3, 3.5)
    
    # Student desks in rows
    rows = 5
    cols = 6
    start_x = -7
    start_z = -4
    spacing_x = 2.5
    spacing_z = 3.5
    
    for row in range(rows):
        for col in range(cols):
            desk_x = start_x + col * spacing_x
            desk_z = start_z + row * spacing_z
            
            draw_desk(desk_x, 0, desk_z)
            draw_chair(desk_x, 0, desk_z + 0.8)

def main():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("3D Classroom Visualization")
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    
    camera = Camera()
    clock = pygame.time.Clock()
    
    mouse_pressed = False
    last_mouse_pos = None
    
    print("=== 3D Classroom Controls ===")
    print("Left Mouse: Rotate camera")
    print("Scroll Wheel: Zoom in/out")
    print("Arrow Keys: Rotate camera")
    print("ESC or close window: Exit")
    print("===========================")
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pressed = True
                    last_mouse_pos = pygame.mouse.get_pos()
                elif event.button == 4:
                    camera.distance = max(10, camera.distance - 1)
                elif event.button == 5:
                    camera.distance = min(50, camera.distance + 1)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_pressed = False
            elif event.type == pygame.MOUSEMOTION:
                if mouse_pressed and last_mouse_pos:
                    dx = event.pos[0] - last_mouse_pos[0]
                    dy = event.pos[1] - last_mouse_pos[1]
                    camera.angle_y += dx * 0.5
                    camera.angle_x = max(-90, min(90, camera.angle_x + dy * 0.5))
                    last_mouse_pos = event.pos
        
        # Keyboard controls
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            camera.angle_y -= 2
        if keys[pygame.K_RIGHT]:
            camera.angle_y += 2
        if keys[pygame.K_UP]:
            camera.angle_x = min(90, camera.angle_x + 2)
        if keys[pygame.K_DOWN]:
            camera.angle_x = max(-90, camera.angle_x - 2)
        if keys[pygame.K_EQUALS]:
            camera.distance = max(10, camera.distance - 0.5)
        if keys[pygame.K_MINUS]:
            camera.distance = min(50, camera.distance + 0.5)
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        glMatrixMode(GL_PROJECTION)
        camera.apply_projection()
        
        glMatrixMode(GL_MODELVIEW)
        camera.apply_view()
        
        setup_lighting()
        
        draw_classroom()
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()
