# 3D Classroom Visualization

## Overview
A Python-based 3D classroom visualization application using Pygame and PyOpenGL. The project renders an interactive 3D classroom scene with realistic furniture, lighting effects, and camera controls.

## Project Purpose
This application creates a fully interactive 3D classroom environment that can be explored from different angles. Users can rotate the camera, zoom in/out, and view the classroom from various perspectives.

## Features
- **3D Classroom Scene**: Complete classroom with desks, chairs, teacher's desk, chalkboard, bookshelf, and bulletin board
- **Interactive Camera Controls**: Mouse and keyboard controls for rotating and zooming
- **Realistic Lighting**: Ambient lighting and window light simulation
- **Window Effects**: Windows with glass transparency and flowing curtains
- **Multiple Student Desks**: 5 rows × 6 columns of student desks arranged in classroom layout
- **Detailed Furniture Models**: All furniture rendered as 3D models with proper proportions

## Controls
- **Left Mouse Button**: Click and drag to rotate camera (360° horizontal, full vertical including top-down view)
- **Scroll Wheel**: Zoom in/out
- **Arrow Keys**: Rotate camera view (can rotate to see from directly above or below)
- **+/= Key**: Zoom in
- **- Key**: Zoom out
- **ESC**: Exit application

## Technical Architecture

### Dependencies
- **Python 3.11**: Programming language
- **Pygame**: Window management and input handling
- **PyOpenGL**: 3D rendering
- **NumPy**: Mathematical operations for camera and transformations
- **System packages**: mesa, libglvnd, xorg.libX11, xorg.libXext (for OpenGL support)

### Key Components

#### Camera System (`Camera` class)
- Manages view position, rotation angles, and distance
- Implements custom perspective and look-at transformations for headless environments
- Supports both mouse and keyboard input
- Full 360° rotation with ability to view from directly above (top-down) or below
- Automatic gimbal lock prevention when viewing from extreme angles

#### 3D Models
- `draw_cube()`: Base primitive for creating furniture
- `draw_desk()`: Student desk with desktop and legs
- `draw_chair()`: Chair with seat, backrest, and legs
- `draw_teacher_desk()`: Larger desk with drawers
- `draw_chalkboard()`: Wall-mounted chalkboard with frame
- `draw_bookshelf()`: Multi-shelf bookcase with colored books
- `draw_bulletin_board()`: Notice board with papers
- `draw_window()`: Transparent window panes with frames
- `draw_curtain()`: Flowing curtain effect with wave pattern

#### Lighting System
- `GL_LIGHT0`: Ambient ceiling light
- `GL_LIGHT1`: Directional window light (simulating sunlight)
- Material-based coloring for realistic appearance

#### Scene Layout
- Floor with tile grid pattern
- Two walls (back and right side) - left wall removed for open view
- 30 student desks arranged in rows
- Teacher's desk at front
- Chalkboard on back wall
- Bookshelf on right side of classroom
- Bulletin board on right wall
- No ceiling for better top-down viewing

## Implementation Details

### Headless Environment Support
The application uses custom implementations of `gluPerspective` and `gluLookAt` to work in headless/VNC environments where standard GLU functions may not be available:
- `perspective()`: Manual perspective projection matrix calculation
- `look_at()`: Manual view transformation matrix calculation

### Color Scheme
- Walls: Light beige/cream tones
- Floor: Light brown with grid lines
- Desks: Wood brown shades
- Chairs: Medium brown
- Chalkboard: Dark green
- Windows: Light blue with transparency
- Curtains: White with transparency

## Current State
The application is fully functional and running in VNC mode. The 3D classroom can be explored interactively with smooth camera controls.

## Recent Changes (October 15, 2025)
- Initial implementation of 3D classroom visualization
- Created all furniture models and classroom layout
- Implemented lighting system with ambient and directional lights
- Added interactive camera controls with mouse and keyboard support
- Fixed headless environment compatibility by implementing custom GLU functions
- Installed system dependencies for OpenGL support (mesa, libglvnd, X11 libraries)
- Configured VNC workflow for desktop application display
- Enhanced camera to allow full vertical rotation including top-down and bottom-up views
- Implemented automatic gimbal lock prevention for extreme viewing angles

## Future Enhancements
Potential improvements that could be added:
- Higher polygon count models with more detail
- Texture mapping for realistic surfaces
- Animated curtains with physics simulation
- Object interaction (opening doors, moving chairs)
- Advanced shadow rendering and ambient occlusion
- Export to 3D formats (OBJ, FBX)
- Additional classroom props (clock, calendar, student materials)
