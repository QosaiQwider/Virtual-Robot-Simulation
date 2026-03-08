# Virtual Robot Simulation

## Description

This project implements a virtual autonomous robot operating in a 2D grid environment using Python.

The robot moves inside a grid map that contains obstacles and a goal location. The objective of the robot is to automatically navigate from its starting position to the goal while avoiding obstacles.

To find the shortest path to the goal, the robot uses the **Breadth-First Search (BFS)** algorithm.

The environment also includes **dynamic obstacles** that move randomly during the simulation. If a dynamic obstacle blocks the robot's path, the robot automatically recalculates a new path using BFS.

The simulation is visualized using a **graphical interface built with the Pygame library**, allowing the environment and robot movements to be displayed in real time.

Originally, the simulation logic was tested using a terminal-based grid display. After validating the logic, a graphical renderer using Pygame was implemented to improve visualization.


---

# Features

- 2D grid-based environment
- Static obstacles
- Dynamic moving obstacles
- Autonomous robot navigation
- BFS path planning algorithm
- Automatic path re-planning when obstacles block the path
- Robot sensing system
- Robot internal state system
- Step-by-step simulation loop
- Graphical visualization using Pygame
- Image-based environment elements (robot, obstacles, goal)


---

# Environment / Visualization

The environment is represented as a **2D grid map**.

Each cell in the grid can contain one of the following elements:

| Symbol | Meaning |
|------|------|
| Empty cell | Free space |
| Obstacle | Blocked cell |
| Goal | Target location |
| Robot | Autonomous agent |

Example conceptual grid:



R . . . . .
. # . . . .
. . . . . .
. . . G . .

In the graphical simulation:

| Element | Representation |
|------|------|
| Empty cell | Blue grid square |
| Robot | Chicken image |
| Obstacle | Cat image |
| Goal | Egg image |

The graphical renderer uses **Pygame** to display the grid environment and update the robot's movement step by step.

Grid lines are drawn to clearly separate cells, and images are scaled to match the grid cell size.


---

# Robot Model

The robot has the following properties:

- Position `(x, y)`
- Direction (North, East, South, West)
- Internal state
- Planned path to the goal

Robot states include:

- **IDLE** – Robot is waiting
- **MOVING** – Robot is moving forward
- **AVOIDING** – Robot encountered an obstacle
- **FINISHED** – Robot reached the goal
- **STUCK** – Robot cannot find a valid path

The robot can perform the following actions:

- Move forward
- Turn left
- Turn right
- Sense the cell in front of it
- Recalculate the path when obstacles appear


---

# Path Planning Algorithm

The robot uses the **Breadth-First Search (BFS)** algorithm to compute the shortest path to the goal.

BFS works by exploring the grid **level by level** starting from the robot's current position.

Steps of the algorithm:

1. Start from the robot's current location.
2. Add the start node to a queue.
3. Explore neighboring cells (up, down, left, right).
4. Ignore cells that contain obstacles or were already visited.
5. Continue exploring until the goal is found.
6. Reconstruct the shortest path using parent nodes.

Because the grid is unweighted, BFS guarantees finding the **shortest path** to the goal.


---

# Dynamic Obstacles

Some obstacles in the environment are **dynamic obstacles**.

Dynamic obstacles move randomly during each simulation step.

Movement rules include:

- Obstacles cannot move outside the grid
- Obstacles cannot move onto the goal cell
- Obstacles cannot move onto the robot's current position
- Obstacles can only move to empty cells

If a dynamic obstacle blocks the robot's planned path, the robot detects the change and recalculates a new path using BFS.


---

# Simulation Loop

The simulation runs using a **step-based loop**.

Each simulation step performs the following operations:

1. Move dynamic obstacles
2. Robot senses the environment
3. Robot decides the next action
4. Robot moves toward the next step in the path
5. Environment is rendered using Pygame

The simulation stops when:

- The robot reaches the goal
- The robot becomes stuck and no valid path exists
- The maximum number of steps is reached


---

# Installation

Requirements:

- Python 3.x

Libraries used:

- enum
- collections
- random
- time
- pygame (for graphical visualization)

Install pygame if needed:
    pip install pygame


---

# Usage

Run the simulation using:
    python VirtualRobot.py

A Pygame window will open displaying the grid environment, robot, obstacles, and goal.

The robot will automatically navigate toward the goal while avoiding obstacles.


---

# Project Structure

VirtualRobot.py
assets/
Chicken.png
cat.png
egg.png


Main Components:

## Enums

- `CellType`
- `Direction`
- `RobotState`

## Classes

### Environment

Responsible for:

- Grid creation
- Map generation
- Static obstacle placement
- Dynamic obstacle movement
- Environment state management

### Robot

Responsible for:

- Robot movement
- Sensor logic
- Path planning using BFS
- Decision making
- State management

### Renderer

Responsible for:

- Pygame graphical visualization
- Grid drawing
- Rendering robot image
- Rendering obstacle and goal images
- Updating the simulation display

### Simulation

Responsible for:

- Simulation loop
- Step-by-step execution
- Environment updates
- Termination conditions

### Main

Responsible for:

- Initializing the environment
- Creating the robot
- Starting the simulation


---

# Future Improvements

Possible future improvements include:

- Implementing additional path planning algorithms such as A* or Dijkstra
- Adding multiple robots in the environment
- Implementing learning-based navigation strategies
- Improving obstacle movement behavior
- Adding interactive controls to modify the simulation


---

# Author

Qosai Qwaider  
120220733  
Artificial Intelligence Engineering Student

