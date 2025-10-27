import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import datetime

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
    if np.linalg.norm(f) == 0: return
    f = f / np.linalg.norm(f)
    
    up = np.array([up_x, up_y, up_z])
    if np.linalg.norm(up) == 0: return
    s = np.cross(f, up)
    if np.linalg.norm(s) == 0: return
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
        
        look_at(eye_x, eye_y, eye_z,
                self.target[0], self.target[1], self.target[2],
                0, 1, 0)

def draw_cube(width, height, depth, color):
    glColor3fv(color)
    vertices = [
        [-width/2, -height/2, -depth/2], [width/2, -height/2, -depth/2],
        [width/2, height/2, -depth/2], [-width/2, height/2, -depth/2],
        [-width/2, -height/2, depth/2], [width/2, -height/2, depth/2],
        [width/2, height/2, depth/2], [-width/2, height/2, depth/2]
    ]
    
    faces = [ (0,1,2,3), (4,5,6,7), (0,1,5,4), (2,3,7,6), (0,3,7,4), (1,2,6,5) ]
    
    glBegin(GL_QUADS)
    for face in faces:
        for vertex in face:
            glVertex3fv(vertices[vertex])
    glEnd()
    
    glColor3f(0.2, 0.2, 0.2)
    glLineWidth(1)
    edges = [ (0,1), (1,2), (2,3), (3,0), (4,5), (5,6), (6,7), (7,4), (0,4), (1,5), (2,6), (3,7) ]
    glBegin(GL_LINES)
    for edge in edges:
        for vertex in edge:
            glVertex3fv(vertices[vertex])
    glEnd()

def draw_sphere(radius, slices, stacks, color):
    glColor3fv(color)
    quadric = gluNewQuadric()
    gluSphere(quadric, radius, slices, stacks)
    gluDeleteQuadric(quadric)

def draw_cylinder(radius, height, sides=16, color=(1,1,1)):
    glColor3fv(color)
    quadric = gluNewQuadric()
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    glTranslatef(0, 0, -height/2)
    gluCylinder(quadric, radius, radius, height, sides, 1)
    gluDisk(quadric, 0, radius, sides, 1)
    glTranslatef(0, 0, height)
    gluDisk(quadric, 0, radius, sides, 1)
    glPopMatrix()
    gluDeleteQuadric(quadric)

def draw_hand(palm_radius, finger_length, finger_radius, color):
    glPushMatrix()
    
    draw_sphere(palm_radius, 8, 8, color)
    
    for i in range(4):
        glPushMatrix()
        angle_y = -30 + i * 20
        glRotatef(angle_y, 0, 1, 0)
        glRotatef(-10, 1, 0, 0)
        glTranslatef(0, palm_radius * 0.3, palm_radius * 0.9)
        
        segment_length = finger_length / 2.0
        draw_cylinder(finger_radius, segment_length, 4, color)
        
        glTranslatef(0, 0, segment_length)
        glRotatef(-20, 1, 0, 0)
        draw_cylinder(finger_radius, segment_length, 4, color)
        glPopMatrix()

    glPushMatrix()
    glTranslatef(palm_radius * 0.6, palm_radius * 0.2, palm_radius * 0.6)
    glRotatef(45, 0, 1, 0)
    glRotatef(45, 1, 0, 0)
    
    thumb_segment_length = (finger_length * 0.7) / 2.0
    draw_cylinder(finger_radius * 1.1, thumb_segment_length, 4, color)
    
    glTranslatef(0, 0, thumb_segment_length)
    glRotatef(-30, 1, 0, 0)
    draw_cylinder(finger_radius * 1.1, thumb_segment_length, 4, color)
    glPopMatrix()
    
    glPopMatrix()

def draw_desk(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    glPushMatrix()
    glTranslatef(0, 0.75, 0)
    draw_cube(1.2, 0.05, 0.8, (0.7, 0.5, 0.3))
    glPopMatrix()
    
    leg_positions = [(-0.5, 0.375, -0.35), (0.5, 0.375, -0.35), (-0.5, 0.375, 0.35), (0.5, 0.375, 0.35)]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cylinder(0.04, 0.75, 8, (0.5, 0.4, 0.2))
        glPopMatrix()
    
    glPopMatrix()

def draw_chair(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    glPushMatrix()
    glTranslatef(0, 0.45, 0)
    draw_cube(0.5, 0.05, 0.5, (0.6, 0.4, 0.2))
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 0.75, 0.22)
    draw_cube(0.5, 0.6, 0.06, (0.6, 0.4, 0.2))
    glPopMatrix()
    
    leg_positions = [(-0.2, 0.225, -0.2), (0.2, 0.225, -0.2), (-0.2, 0.225, 0.2), (0.2, 0.225, 0.2)]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cylinder(0.03, 0.45, 8, (0.5, 0.3, 0.1))
        glPopMatrix()
    
    glPopMatrix()

def draw_student(x, y, z, animation_time, shirt_color, is_raising_hand=False):
    glPushMatrix()
    glTranslatef(x, y + 0.6, z - 0.1)
    
    # Torso
    glPushMatrix()
    glScalef(1.0, 1.4, 0.8)
    draw_sphere(0.2, 16, 16, shirt_color)
    glPopMatrix()
    
    # Head
    head_bob = 0.02 * math.sin(animation_time / 300.0)
    glPushMatrix()
    glTranslatef(0, 0.4 + head_bob, 0)
    draw_sphere(0.15, 16, 16, (0.9, 0.7, 0.6))
    
    # Hair
    glPushMatrix()
    glTranslatef(0, 0.05, 0)
    draw_sphere(0.16, 16, 16, (0.2, 0.1, 0.1))
    glPopMatrix()
    glPopMatrix()
    
    skin_color = (0.9, 0.7, 0.6)
    upper_arm_length = 0.25
    forearm_length = 0.25

    # Left Arm - (Unchanged) Resting on the desk
    glPushMatrix() 
    glTranslatef(-0.18, 0.1, 0.0) # Shoulder position
    glRotatef(20, 0, 0, 1) # Swing arm out slightly
    glRotatef(60, 1, 0, 0) # Rotate arm forward and down
    glPushMatrix()
    glTranslatef(0, -upper_arm_length / 2, 0)
    draw_cylinder(0.04, upper_arm_length, 8, skin_color)
    glPopMatrix()
    glTranslatef(0, -upper_arm_length, 0)
    glRotatef(-75, 1, 0, 0) # Bend elbow up to be horizontal
    glRotatef(-10, 0, 0, 1)
    glPushMatrix()
    glTranslatef(0, -forearm_length / 2, 0)
    draw_cylinder(0.04, forearm_length, 8, skin_color)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -forearm_length, 0)
    glRotatef(-15, 1, 0, 0) # Adjust hand angle to be flat
    glFrontFace(GL_CW)
    glScalef(-1, 1, 1) # Mirror for left hand
    draw_hand(0.06, 0.12, 0.02, skin_color)
    glFrontFace(GL_CCW)
    glPopMatrix()
    glPopMatrix()

    # === MODIFIED Right Arm ===
    # Now checks if the hand should be raised or resting
    glPushMatrix()
    glTranslatef(0.18, 0.1, 0.0) # Shoulder position

    if is_raising_hand:
        # --- Raised Hand Pose ---
        glRotatef(-110, 1, 0, 0) # Rotate upper arm up
        glRotatef(-10, 0, 0, 1)  # Swing arm out
        glPushMatrix()
        glTranslatef(0, -upper_arm_length / 2, 0)
        draw_cylinder(0.04, upper_arm_length, 8, skin_color)
        glPopMatrix()
        
        glTranslatef(0, -upper_arm_length, 0)
        glRotatef(20, 1, 0, 0) # Slight elbow bend
        glPushMatrix()
        glTranslatef(0, -forearm_length / 2, 0)
        draw_cylinder(0.04, forearm_length, 8, skin_color)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, -forearm_length, 0)
        draw_hand(0.06, 0.12, 0.02, skin_color)
        glPopMatrix()
    
    else:
        # --- Original Resting on Desk Pose ---
        glRotatef(-20, 0, 0, 1) # Swing arm out slightly
        glRotatef(60, 1, 0, 0) # Rotate arm forward and down
        glPushMatrix()
        glTranslatef(0, -upper_arm_length / 2, 0)
        draw_cylinder(0.04, upper_arm_length, 8, skin_color)
        glPopMatrix()

        glTranslatef(0, -upper_arm_length, 0)
        glRotatef(-75, 1, 0, 0) # Bend elbow up to be horizontal
        glRotatef(10, 0, 0, 1)
        glPushMatrix()
        glTranslatef(0, -forearm_length / 2, 0)
        draw_cylinder(0.04, forearm_length, 8, skin_color)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, -forearm_length, 0)
        glRotatef(-15, 1, 0, 0) # Adjust hand angle to be flat
        draw_hand(0.06, 0.12, 0.02, skin_color)
        glPopMatrix()

    glPopMatrix() # End of Right Arm
    
    glPopMatrix() # End of Student

def draw_teacher(x, y, z, animation_time, angle_y):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(angle_y, 0, 1, 0) # Orient the teacher

    # Torso
    glPushMatrix()
    glTranslatef(0, 0.85, 0)
    glScalef(1.0, 1.5, 0.8)
    draw_sphere(0.25, 16, 16, (0.2, 0.2, 0.5)) # Blue shirt
    glPopMatrix()

    # Head
    glPushMatrix()
    glTranslatef(0, 1.45, 0)
    draw_sphere(0.18, 16, 16, (0.9, 0.7, 0.6)) # Skin tone
    glPopMatrix()

    skin_color = (0.9, 0.7, 0.6)
    leg_color = (0.1, 0.1, 0.1)
    walk_cycle = math.sin(animation_time / 200.0) * 30

    # Left Leg
    glPushMatrix()
    glTranslatef(-0.1, 0.45, 0)
    glRotatef(-walk_cycle, 1, 0, 0)
    draw_cylinder(0.06, 0.9, 8, leg_color)
    glPopMatrix()

    # Right Leg
    glPushMatrix()
    glTranslatef(0.1, 0.45, 0)
    glRotatef(walk_cycle, 1, 0, 0)
    draw_cylinder(0.06, 0.9, 8, leg_color)
    glPopMatrix()
    
    # Left Arm
    glPushMatrix()
    glTranslatef(-0.25, 1.1, 0)
    glRotatef(walk_cycle, 1, 0, 0)
    draw_cylinder(0.05, 0.6, 8, skin_color)
    glPopMatrix()

    # Right Arm
    glPushMatrix()
    glTranslatef(0.25, 1.1, 0)
    glRotatef(-walk_cycle, 1, 0, 0)
    draw_cylinder(0.05, 0.6, 8, skin_color)
    glPopMatrix()

    glPopMatrix()

def draw_books(x, y, z, color):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(20, 0, 1, 0)
    draw_cube(0.2, 0.04, 0.3, color)
    glPopMatrix()

def draw_clock(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    draw_cylinder(0.8, 0.1, 32, (0.95, 0.95, 0.9))
    
    glColor3f(0.3, 0.3, 0.3)
    glLineWidth(3)
    glBegin(GL_LINE_LOOP)
    for i in range(100):
        angle = 2 * math.pi * i / 100
        glVertex3f(0.8 * math.cos(angle), 0.06, 0.8 * math.sin(angle))
    glEnd()

    now = datetime.datetime.now()
    hour, minute, second = now.hour, now.minute, now.second

    hour_angle = -(hour % 12 + minute / 60) / 12 * 360
    glPushMatrix()
    glRotatef(hour_angle, 0, 1, 0)
    glColor3f(0.1, 0.1, 0.1); glLineWidth(4); glBegin(GL_LINES)
    glVertex3f(0, 0.06, 0); glVertex3f(0.4, 0.06, 0)
    glEnd(); glPopMatrix()

    minute_angle = -(minute + second / 60) / 60 * 360
    glPushMatrix()
    glRotatef(minute_angle, 0, 1, 0)
    glColor3f(0.1, 0.1, 0.1); glLineWidth(2); glBegin(GL_LINES)
    glVertex3f(0, 0.06, 0); glVertex3f(0.6, 0.06, 0)
    glEnd(); glPopMatrix()

    second_angle = -(second / 60) * 360
    glPushMatrix()
    glRotatef(second_angle, 0, 1, 0)
    glColor3f(0.8, 0.1, 0.1); glLineWidth(1); glBegin(GL_LINES)
    glVertex3f(0, 0.06, 0); glVertex3f(0.7, 0.06, 0)
    glEnd(); glPopMatrix()
    
    glPopMatrix()

def draw_teacher_desk(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    glPushMatrix()
    glTranslatef(0, 0.8, 0)
    draw_cube(2.5, 0.08, 1.2, (0.6, 0.45, 0.25))
    glPopMatrix()
    
    leg_positions = [(-1.1, 0.4, -0.5), (1.1, 0.4, -0.5), (-1.1, 0.4, 0.5), (1.1, 0.4, 0.5)]
    for leg_x, leg_y, leg_z in leg_positions:
        glPushMatrix()
        glTranslatef(leg_x, leg_y, leg_z)
        draw_cylinder(0.08, 0.8, 8, (0.5, 0.35, 0.2))
        glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0.8, 0.4, 0)
    draw_cube(0.6, 0.8, 1.0, (0.55, 0.4, 0.22))
    glPopMatrix()
    
    glPopMatrix()

def draw_chalkboard(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    draw_cube(4.0, 2.0, 0.1, (0.2, 0.4, 0.2))
    glColor3f(0.5, 0.35, 0.2); glLineWidth(4); glBegin(GL_LINE_LOOP)
    glVertex3f(-2.05, -1.05, 0.06); glVertex3f(2.05, -1.05, 0.06); glVertex3f(2.05, 1.05, 0.06); glVertex3f(-2.05, 1.05, 0.06)
    glEnd(); glPopMatrix()

def draw_projector_screen(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    draw_cube(5.2, 0.2, 0.2, (0.8, 0.8, 0.8))
    draw_cube(5.0, 3.0, 0.05, (1, 1, 1))
    glPopMatrix()

def draw_projector(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    draw_cylinder(0.05, 1.0, 12, (0.7, 0.7, 0.7))
    glTranslatef(0, -0.6, 0)
    draw_cube(0.8, 0.3, 1.0, (0.9, 0.9, 0.9))
    glTranslatef(0, 0, -0.6)
    draw_cylinder(0.15, 0.2, 16, (0.1, 0.1, 0.1))
    glPopMatrix()

def draw_bookshelf(x, y, z, book_colors):
    glPushMatrix()
    glTranslatef(x, y, z)
    glPushMatrix()
    glTranslatef(0, 0, -0.2)
    draw_cube(1.5, 2.5, 0.1, (0.6, 0.4, 0.2))
    glPopMatrix()
    for shelf_y in [-1.0, -0.3, 0.4, 1.1]:
        glPushMatrix(); glTranslatef(0, shelf_y, 0)
        draw_cube(1.4, 0.05, 0.4, (0.65, 0.45, 0.25)); glPopMatrix()
    shelf_heights = [-0.75, -0.05, 0.65]
    for shelf_height in shelf_heights:
        for i, color in enumerate(book_colors[:4]):
            glPushMatrix(); glTranslatef(-0.5 + i*0.3, shelf_height, 0)
            draw_cube(0.15, 0.4, 0.3, color); glPopMatrix()
    glPopMatrix()

def draw_bulletin_board(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    draw_cube(1.5, 1.2, 0.05, (0.8, 0.7, 0.5))
    paper_positions = [(-0.4, 0.3), (0.2, 0.4), (-0.3, -0.2), (0.3, -0.3)]
    for px, py in paper_positions:
        glPushMatrix(); glTranslatef(px, py, 0.03)
        draw_cube(0.3, 0.35, 0.01, (0.95, 0.95, 0.9)); glPopMatrix()
    glPopMatrix()

def draw_light_fixture(x, y, z, is_on):
    glPushMatrix()
    glTranslatef(x, y, z)
    draw_cube(3.0, 0.1, 0.5, (0.6, 0.6, 0.6))
    light_color = (1.0, 1.0, 0.95) if is_on else (0.5, 0.5, 0.5)
    draw_cube(2.8, 0.08, 0.3, light_color)
    glPopMatrix()

def draw_door_and_frame(angle):
    door_width, door_height, door_depth = 2.0, 3.0, 0.1
    glPushMatrix()
    glTranslatef(15.0, 0, 8.0 + door_width/2)
    glRotatef(-angle, 0, 1, 0)
    glTranslatef(0, door_height/2, -door_width/2)
    draw_cube(door_depth, door_height, door_width, (0.6, 0.4, 0.2))
    glTranslatef(0, 0, -door_width/2 + 0.2)
    draw_sphere(0.1, 8, 8, (0.9, 0.8, 0.2))
    glPopMatrix()

def draw_window(x, y, z):
    width, height = 3.0, 2.5
    glPushMatrix()
    glTranslatef(x, y, z)
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4fv((0.7, 0.85, 0.95, 0.3))
    # Draw the glass with the transparent color
    draw_cube(width, height, 0.05, (0.7, 0.85, 0.95))
    glDisable(GL_BLEND)
    
    # Draw the frame (slightly thicker)
    frame_color = (0.6, 0.6, 0.6)
    frame_width = 0.1
    glPushMatrix()
    glTranslatef(0, (height/2) - (frame_width/2), 0)
    draw_cube(width, frame_width, 0.1, frame_color) # Top frame
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -(height/2) + (frame_width/2), 0)
    draw_cube(width, frame_width, 0.1, frame_color) # Bottom frame
    glPopMatrix()
    glPushMatrix()
    glTranslatef((width/2) - (frame_width/2), 0, 0)
    draw_cube(frame_width, height, 0.1, frame_color) # Right frame
    glPopMatrix()
    glPushMatrix()
    glTranslatef(-(width/2) + (frame_width/2), 0, 0)
    draw_cube(frame_width, height, 0.1, frame_color) # Left frame
    glPopMatrix()
    
    # Draw the mullion (cross-bar)
    glPushMatrix()
    draw_cube(frame_width, height, 0.08, frame_color) # Vertical
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0.2, 0)
    draw_cube(width, frame_width, 0.08, frame_color) # Horizontal
    glPopMatrix()
    
    glPopMatrix()

def draw_floor():
    glColor3f(0.85, 0.8, 0.75)
    glBegin(GL_QUADS); glVertex3f(-15, 0, -12); glVertex3f(15, 0, -12); glVertex3f(15, 0, 12); glVertex3f(-15, 0, 12); glEnd()
    glColor3f(0.7, 0.65, 0.6); glLineWidth(1); glBegin(GL_LINES)
    for i in range(-15, 16, 2): glVertex3f(i, 0.01, -12); glVertex3f(i, 0.01, 12)
    for i in range(-12, 13, 2): glVertex3f(-15, 0.01, i); glVertex3f(15, 0.01, i)
    glEnd()

def draw_walls():
    top_color, bottom_color = (0.92, 0.9, 0.88), (0.85, 0.8, 0.7)
    divider_y, wall_x_right = 2.5, 15.0
    door_y_end, door_z_start, door_z_end = 3.0, 7.0, 9.0

    # Back wall (z = -12)
    glColor3fv(bottom_color); glBegin(GL_QUADS); glVertex3f(-15,0,-12); glVertex3f(15,0,-12); glVertex3f(15,divider_y,-12); glVertex3f(-15,divider_y,-12); glEnd()
    glColor3fv(top_color); glBegin(GL_QUADS); glVertex3f(-15,divider_y,-12); glVertex3f(15,divider_y,-12); glVertex3f(15,6,-12); glVertex3f(-15,6,-12); glEnd()
    
    # Right wall with doorway (x = 15.0)
    glColor3fv(bottom_color); glBegin(GL_QUADS); glVertex3f(wall_x_right,0,-12); glVertex3f(wall_x_right,0,door_z_start); glVertex3f(wall_x_right,divider_y,door_z_start); glVertex3f(wall_x_right,divider_y,-12); glEnd()
    glColor3fv(top_color); glBegin(GL_QUADS); glVertex3f(wall_x_right,divider_y,-12); glVertex3f(wall_x_right,divider_y,door_z_start); glVertex3f(wall_x_right,6,door_z_start); glVertex3f(wall_x_right,6,-12); glEnd()
    glColor3fv(bottom_color); glBegin(GL_QUADS); glVertex3f(wall_x_right,0,door_z_end); glVertex3f(wall_x_right,0,12); glVertex3f(wall_x_right,divider_y,12); glVertex3f(wall_x_right,divider_y,door_z_end); glEnd()
    glColor3fv(top_color); glBegin(GL_QUADS); glVertex3f(wall_x_right,divider_y,door_z_end); glVertex3f(wall_x_right,divider_y,12); glVertex3f(wall_x_right,6,12); glVertex3f(wall_x_right,6,door_z_end); glEnd()
    glColor3fv(top_color); glBegin(GL_QUADS); glVertex3f(wall_x_right,door_y_end,door_z_start); glVertex3f(wall_x_right,door_y_end,door_z_end); glVertex3f(wall_x_right,6,door_z_end); glVertex3f(wall_x_right,6,door_z_start); glEnd()

    # --- LEFT WALL REMOVED ---


def draw_ceiling():
    glColor3f(0.98, 0.98, 0.96)
    glBegin(GL_QUADS)
    glVertex3f(-15, 6, -12); glVertex3f(15, 6, -12); glVertex3f(15, 6, 12); glVertex3f(-15, 6, 12)
    glEnd()

def setup_lighting():
    glEnable(GL_LIGHTING); glEnable(GL_LIGHT0); glEnable(GL_LIGHT1); glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.6, 0.6, 0.6, 1.0])
    glLightfv(GL_LIGHT0, GL_POSITION, [0, 5, 0, 1.0])
    glLightfv(GL_LIGHT1, GL_AMBIENT, [0.2, 0.2, 0.15, 1.0])
    glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.8, 0.8, 0.7, 1.0])
    glLightfv(GL_LIGHT1, GL_SPECULAR, [1.0, 1.0, 0.9, 1.0])
    glLightfv(GL_LIGHT1, GL_POSITION, [-1, 0.7, 0.5, 0.0])

book_colors = [(0.8,0.2,0.2), (0.2,0.3,0.8), (0.3,0.6,0.3), (0.7,0.5,0.2), (0.5,0.2,0.5), (0.2,0.6,0.6)]
student_shirt_colors = [(0.8,0.2,0.2), (0.2,0.8,0.2), (0.2,0.2,0.8), (0.8,0.8,0.2), (0.8,0.2,0.8), (0.2,0.8,0.8)]

# --- Teacher path to walk through aisles ---
# Aisle 3 (between col 2 and 3) x = -0.75
# Aisle 4 (between col 3 and 4) x =  1.75
teacher_path = [
    np.array([-10, -5]),  # 0. Start back-left (of front area)
    np.array([-0.75, -5]), # 1. Walk to front of Aisle 3 (INTERACTION TRIGGER)
    np.array([-0.75, 11]), # 2. Walk down Aisle 3
    np.array([1.75, 11]),  # 3. Walk across back to Aisle 4
    np.array([1.75, -5]),  # 4. Walk up Aisle 4
    np.array([10, -5]),   # 5. Walk to front-right
    np.array([10, 10]),   # 6. Walk to back-right
    np.array([-10, 10]),  # 7. Walk to back-left (loops to start)
]

# --- MODIFIED: Signature changed to accept student_to_ask_coords ---
def draw_classroom(animation_time, lights_on, door_angle, teacher_pos, teacher_angle, student_hand_raised, student_to_ask_coords):
    glPushMatrix()
    glRotatef(180, 0, 1, 0)

    draw_floor()
    draw_walls() # This now draws the scene without the left wall
    draw_ceiling()
    draw_door_and_frame(door_angle)

    if lights_on: setup_lighting()
    else: glDisable(GL_LIGHTING)

    light_positions = [(-5, 5.9, -2), (5, 5.9, -2), (-5, 5.9, 6), (5, 5.9, 6)]
    for lx, ly, lz in light_positions: draw_light_fixture(lx, ly, lz, lights_on)

    draw_teacher_desk(0, 0, -9)
    draw_chalkboard(-4, 3, -11.9) 
    draw_projector_screen(2.5, 3.2, -11.8) 
    
    glPushMatrix(); glTranslatef(14.75, 1.25, -9); glRotatef(-90, 0, 1, 0)
    draw_bookshelf(0, 0, 0, book_colors); glPopMatrix()

    glPushMatrix(); glTranslatef(14.975, 3, -3); glRotatef(-90, 0, 1, 0)
    draw_bulletin_board(0, 0, 0); glPopMatrix()

    glPushMatrix(); glTranslatef(14.9, 3.5, 0); glRotatef(90, 0, 0, 1)
    draw_clock(0,0,0); glPopMatrix()
    
    rows, cols = 5, 6
    start_x, start_z = -7, -4
    spacing_x, spacing_z = 2.5, 3.5
        
    for row in range(rows):
        for col in range(cols):
            desk_x, desk_z = start_x + col*spacing_x, start_z + row*spacing_z
            draw_desk(desk_x, 0, desk_z)
            book_color_seed = (row * cols + col) % len(book_colors)
            draw_books(desk_x, 0.77, desk_z, book_colors[book_color_seed])
            chair_x, chair_z = desk_x, desk_z + 0.8
            draw_chair(chair_x, 0, chair_z)
            shirt_color_seed = (row * cols + col) % len(student_shirt_colors)
            shirt_color = student_shirt_colors[shirt_color_seed]
            
            # --- MODIFIED: Check if this is the target student ---
            is_raising_hand = False
            if student_hand_raised and (row, col) == student_to_ask_coords:
                is_raising_hand = True
                
            draw_student(chair_x, 0, chair_z, animation_time + col*300 + row*500, shirt_color, is_raising_hand)

    draw_projector(0, 5.5, 2)
    draw_teacher(teacher_pos[0], 0, teacher_pos[1], animation_time, teacher_angle)
    
    glPopMatrix()

def main():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("3D Classroom Visualization")
    
    glEnable(GL_DEPTH_TEST)
    
    camera = Camera()
    clock = pygame.time.Clock()
    
    mouse_pressed, last_mouse_pos = False, None
    lights_on, door_open, door_angle = True, False, 0.0
    
    teacher_pos = np.array([-10.0, -5.0])
    target_waypoint_index = 1
    teacher_angle = 0.0
    teacher_speed = 0.05
    
    # --- MODIFIED: New state machine for sequential interaction ---
    student_hand_raised = False
    teacher_wait_start = 0
    student_to_ask_coords = (None, None)
    
    # 0 = on path
    # 1 = walking to s1 (0,2)
    # 2 = talking to s1 (0,2)
    # 3 = walking to s2 (1,2)
    # 4 = talking to s2 (1,2)
    # 5 = walking to s3 (1,0)  <-- NEW
    # 6 = talking to s3 (1,0)  <-- NEW
    interaction_state = 0 
    
    # --- Define student and teacher target positions ---
    rows, cols = 5, 6
    start_x, start_z = -7, -4
    spacing_x, spacing_z = 2.5, 3.5
    aisle_x_pos_1 = teacher_path[1][0] # Aisle between (2) and (3)

    # Student 1 (0, 2)
    student_0_row, student_0_col = 0, 2
    student_0_look_at_pos = np.array([start_x + student_0_col * spacing_x, (start_z + student_0_row * spacing_z) + 0.8])
    student_0_stand_pos = np.array([aisle_x_pos_1, start_z + student_0_row * spacing_z])

    # Student 2 (1, 2)
    student_1_row, student_1_col = 1, 2
    student_1_look_at_pos = np.array([start_x + student_1_col * spacing_x, (start_z + student_1_row * spacing_z) + 0.8])
    student_1_stand_pos = np.array([aisle_x_pos_1, start_z + student_1_row * spacing_z])

    # --- NEW: Student 3 (1, 0) ---
    student_2_row, student_2_col = 1, 0
    student_2_look_at_pos = np.array([start_x + student_2_col * spacing_x, (start_z + student_2_row * spacing_z) + 0.8])
    # Aisle for (1,0) is between col 0 and 1
    aisle_x_pos_2 = (start_x + 0 * spacing_x) + (spacing_x / 2.0) # -7 + 1.25 = -5.75
    student_2_stand_pos = np.array([aisle_x_pos_2, start_z + student_2_row * spacing_z])

    # Temporary targets
    current_target_stand_pos = None
    current_target_look_at_pos = None

    
    print("=== 3D Classroom Controls ===")
    print("Left Mouse + Drag: Rotate camera\nScroll Wheel: Zoom in/out\nArrow Keys: Rotate camera")
    print("L: Toggle lights on/off\nD: Open/Close door\nESC or close window: Exit")
    print("===========================")
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE): running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_l: lights_on = not lights_on
                elif event.key == pygame.K_d: door_open = not door_open
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: mouse_pressed, last_mouse_pos = True, pygame.mouse.get_pos()
                elif event.button == 4: camera.distance = max(10, camera.distance - 1)
                elif event.button == 5: camera.distance = min(50, camera.distance + 1)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1: mouse_pressed = False
            elif event.type == pygame.MOUSEMOTION and mouse_pressed:
                dx, dy = event.pos[0] - last_mouse_pos[0], event.pos[1] - last_mouse_pos[1]
                camera.angle_y += dx * 0.5
                camera.angle_x = max(-89, min(89, camera.angle_x + dy * 0.5))
                last_mouse_pos = event.pos
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: camera.angle_y -= 2
        if keys[pygame.K_RIGHT]: camera.angle_y += 2
        if keys[pygame.K_UP]: camera.angle_x = min(89, camera.angle_x + 2)
        if keys[pygame.K_DOWN]: camera.angle_x = max(-89, camera.angle_x - 2)
        if keys[pygame.K_EQUALS] or keys[pygame.K_PLUS]: camera.distance = max(10, camera.distance - 0.5)
        if keys[pygame.K_MINUS]: camera.distance = min(50, camera.distance + 0.5)

        if door_open and door_angle < 90: door_angle += 4
        elif not door_open and door_angle > 0: door_angle -= 4
        door_angle = max(0, min(90, door_angle))
        
        # --- MODIFIED: Teacher Movement and Interaction State Machine ---
        
        if interaction_state == 0:
            # --- State 0: On main path ---
            target_pos = teacher_path[target_waypoint_index]
            direction = target_pos - teacher_pos
            distance = np.linalg.norm(direction)

            if distance < teacher_speed:
                # Arrived at waypoint
                if target_waypoint_index == 1:
                    # --- === TRIGGER INTERACTION 1 === ---
                    interaction_state = 1
                    student_hand_raised = True
                    student_to_ask_coords = (student_0_row, student_0_col)
                    current_target_stand_pos = student_0_stand_pos
                    current_target_look_at_pos = student_0_look_at_pos
                    teacher_pos = teacher_path[1] # Snap
                else:
                    target_waypoint_index = (target_waypoint_index + 1) % len(teacher_path)
            else:
                teacher_pos += (direction / distance) * teacher_speed

        elif interaction_state == 1:
            # --- State 1: Walking to student 1 (0, 2) ---
            target_pos = current_target_stand_pos
            direction = target_pos - teacher_pos
            distance = np.linalg.norm(direction)

            if distance < teacher_speed:
                # Arrived at student 1
                interaction_state = 2
                teacher_wait_start = pygame.time.get_ticks()
                teacher_pos = current_target_stand_pos # Snap
            else:
                teacher_pos += (direction / distance) * teacher_speed

        elif interaction_state == 2:
            # --- State 2: Talking to student 1 (0, 2) ---
            current_time = pygame.time.get_ticks()
            if current_time - teacher_wait_start > 3000: # Wait 3 sec
                # --- === TRIGGER INTERACTION 2 === ---
                interaction_state = 3
                student_hand_raised = True # Hand stays "up" but now for student 2
                student_to_ask_coords = (student_1_row, student_1_col)
                current_target_stand_pos = student_1_stand_pos
                current_target_look_at_pos = student_1_look_at_pos
                
        elif interaction_state == 3:
            # --- State 3: Walking to student 2 (1, 2) ---
            target_pos = current_target_stand_pos
            direction = target_pos - teacher_pos
            distance = np.linalg.norm(direction)

            if distance < teacher_speed:
                # Arrived at student 2
                interaction_state = 4
                teacher_wait_start = pygame.time.get_ticks()
                teacher_pos = current_target_stand_pos # Snap
            else:
                teacher_pos += (direction / distance) * teacher_speed

        elif interaction_state == 4:
            # --- State 4: Talking to student 2 (1, 2) ---
            current_time = pygame.time.get_ticks()
            if current_time - teacher_wait_start > 3000: # Wait 3 sec
                # --- === MODIFIED: TRIGGER INTERACTION 3 === ---
                interaction_state = 5
                student_hand_raised = True # Hand stays "up" but now for student 3
                student_to_ask_coords = (student_2_row, student_2_col)
                current_target_stand_pos = student_2_stand_pos
                current_target_look_at_pos = student_2_look_at_pos
                
        # --- NEW STATES 5 AND 6 ---
        elif interaction_state == 5:
            # --- State 5: Walking to student 3 (1, 0) ---
            target_pos = current_target_stand_pos
            direction = target_pos - teacher_pos
            distance = np.linalg.norm(direction)

            if distance < teacher_speed:
                # Arrived at student 3
                interaction_state = 6
                teacher_wait_start = pygame.time.get_ticks()
                teacher_pos = current_target_stand_pos # Snap
            else:
                teacher_pos += (direction / distance) * teacher_speed

        elif interaction_state == 6:
            # --- State 6: Talking to student 3 (1, 0) ---
            current_time = pygame.time.get_ticks()
            if current_time - teacher_wait_start > 3000: # Wait 3 sec
                # --- === END ALL INTERACTIONS === ---
                interaction_state = 0
                student_hand_raised = False
                student_to_ask_coords = (None, None)
                # Resume main path
                target_waypoint_index = 2 # Next waypoint after trigger
        

        # --- MODIFIED: Teacher Angle (Look) Logic ---
        if interaction_state == 0:
            # State 0: On path, look at next waypoint
            next_target_pos = teacher_path[target_waypoint_index]
            look_direction = next_target_pos - teacher_pos
        elif interaction_state == 1 or interaction_state == 3 or interaction_state == 5:
            # State 1, 3, 5: Walking to a student, look at stand pos
            look_direction = current_target_stand_pos - teacher_pos
        elif interaction_state == 2 or interaction_state == 4 or interaction_state == 6:
            # State 2, 4, 6: Talking to a student, look at student
            look_direction = current_target_look_at_pos - teacher_pos
        
        # Calculate angle from look direction
        if np.linalg.norm(look_direction) > 0.01: # Avoid division by zero
            teacher_angle = -math.degrees(math.atan2(look_direction[1], look_direction[0])) + 90
        
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_PROJECTION); camera.apply_projection()
        glMatrixMode(GL_MODELVIEW); camera.apply_view()
        
        # --- MODIFIED: Pass the new state to the draw function ---
        draw_classroom(pygame.time.get_ticks(), lights_on, door_angle, teacher_pos, teacher_angle, student_hand_raised, student_to_ask_coords)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()