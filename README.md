
# Overview

The **Autonomous Warehouse Robot Fleet Simulator** is a Python-based simulation that models a fleet of autonomous warehouse robots working cooperatively inside a configurable warehouse environment.

The project was developed as the final project for the **Robotics Programming II** course. It demonstrates the implementation of several robotics and software engineering concepts without relying on robotics frameworks such as ROS.

The simulator allows multiple autonomous robots to transport packages from randomly generated pickup locations to a delivery station while avoiding obstacles, managing battery levels, recharging when necessary, and coordinating tasks through a centralized scheduler.

Unlike a simple robot navigation simulation, this project focuses on designing a complete warehouse management system using object-oriented programming principles, modular software architecture, path-planning algorithms, event-driven simulation, and graphical visualization.

---

# Project Objectives

The project aims to simulate how autonomous warehouse robots cooperate in a real warehouse environment by implementing:

- Multi-Robot Coordination
- Autonomous Package Transportation
- Battery Management
- Dynamic Package Generation
- Intelligent Task Scheduling
- Path Planning Algorithms
- Collision Avoidance
- Real-Time Graphical Visualization
- Event-Driven Simulation
- Configurable Warehouse Maps

---

# Key Features

## Warehouse Environment

- Configurable 2D warehouse
- Automatically generated maps
- Static obstacles
- Dynamic moving obstacles
- Charging stations
- Loading stations
- Delivery stations
- Random warehouse generation
- JSON map support

---

## Multi-Robot Fleet

The simulator supports multiple autonomous robots operating simultaneously.

Each robot maintains its own:

- Position
- Direction
- Current State
- Battery Level
- Assigned Package
- Current Path
- Target Location
- Selected Path Planning Algorithm

Robots operate independently while sharing the warehouse environment safely.

---

## Dynamic Package System

Packages are generated dynamically during the simulation.

Each package contains:

- Package ID
- Pickup Location
- Destination
- Priority
- Current Status
- Assigned Robot

Package states include:

- WAITING
- ASSIGNED
- PICKED_UP
- DELIVERED

Packages appear continuously during the simulation instead of being generated only once.

---

## Intelligent Task Scheduler

A centralized Scheduler is responsible for assigning packages to robots.

The Scheduler performs the following operations:

- Detect waiting packages
- Sort packages according to priority
- Detect available robots
- Ignore robots that need charging
- Find the nearest available robot
- Assign the package automatically

This prevents robots from selecting the same package and ensures efficient task distribution.

---

## Battery Management

Each robot contains an independent battery system.

The battery:

- Decreases after every movement
- Monitors remaining energy continuously
- Calculates whether enough energy remains to reach the nearest charging station
- Interrupts delivery when charging becomes necessary
- Travels automatically to the charging station
- Recharges until the battery becomes full
- Returns to normal operation after charging

This simulates realistic warehouse robot behavior.

---

## Collision Avoidance

Robots are not allowed to occupy the same grid cell.

Collision prevention is implemented using:

- Occupied-cell checking
- Waiting policy
- Automatic path replanning
- Dynamic obstacle avoidance

This allows multiple robots to navigate simultaneously without collisions.

---

# Technologies Used

Programming Language

- Python 3.11

Libraries

- pygame
- random
- json
- heapq
- collections
- enum
- copy
- time

Programming Concepts

- Object-Oriented Programming (OOP)
- Event-Driven Programming
- Multi-Agent Systems
- Path Planning
- Graph Search Algorithms
- State Machines
- Scheduling Algorithms
- Modular Software Architecture

---

# Software Architecture

The project follows a modular object-oriented architecture.

Each class is responsible for a single task, making the system easier to maintain, extend, and debug.

```

## Project Structure

```text
Project/
│
├── assets/
│   ├── Chicken.png
│   ├── Cat.png
│   └── Egg.pn|
│
├── battery.py
├── environment.py
├── enums.py
├── package.py
├── robot.py
├── scheduler.py
├── renderer.py
├── simulation.py
├── main.py
│
├── warehouse_map.json
│
└── README.md
```

---

# Main Components

## Environment

Responsible for:

- Warehouse creation
- Random map generation
- Loading JSON maps
- Static obstacle placement
- Dynamic obstacle movement
- Charging station management
- Delivery station management
- Warehouse state management

---

## Robot

Responsible for:

- Autonomous navigation
- Package transportation
- Battery monitoring
- Path planning
- Obstacle avoidance
- Charging behavior
- Robot state transitions

---

## Scheduler

Responsible for:

- Selecting available robots
- Prioritizing packages
- Assigning delivery tasks
- Managing robot workload

---

## Battery

Responsible for:

- Energy consumption
- Charging process
- Battery percentage calculation
- Charging decision making

---

## Package

Responsible for:

- Package information
- Package priority
- Package status
- Robot assignment

---

## Renderer

Responsible for:

- Graphical visualization
- Sidebar interface
- Drawing robots
- Drawing packages
- Drawing battery bars
- User controls
- Statistics display

---

## Simulation

Responsible for:

- Executing simulation steps
- Dynamic package generation
- Scheduler execution
- Robot updates
- Simulation timing
- Statistics collection
- Replay support

---

# Implemented Algorithms

The simulator currently includes:

- Breadth-First Search (BFS)
- A* Search
- Priority-Based Task Scheduling
- Collision Avoidance
- Dynamic Path Replanning

---

# Path Planning

In this project, I implemented two different path planning algorithms that can be selected from the graphical interface before starting the simulation.

The first algorithm is **Breadth-First Search (BFS)**. It explores the warehouse cell by cell until it finds the destination. Since the warehouse grid is unweighted, BFS always finds the shortest path, but it may visit many unnecessary cells before reaching the goal.

The second algorithm is **A* Search**. This algorithm uses the Manhattan Distance heuristic to estimate how close each position is to the target. Because of this, A* usually reaches the destination faster by exploring fewer cells while still producing the shortest path.

The graphical interface allows switching between BFS and A* so their performance can be compared under the same warehouse conditions.

---

# Robot Workflow

Each robot works independently and follows a simple sequence of actions.

First, the scheduler assigns a package to an available robot. The robot plans a path to the package location, moves to it, picks it up, and then plans another path to the delivery station. After delivering the package, it becomes available again and waits for another task.

If the battery level becomes too low during execution, the robot interrupts its current task, releases the package, moves to the nearest charging station, charges its battery, and then becomes available to receive another task.

---

# Robot States

Each robot changes its state depending on what it is currently doing.

The implemented states are:

- IDLE
- MOVING
- LOADING
- DELIVERING
- CHARGING
- WAITING
- STUCK

These states help organize the robot behavior and simplify the simulation logic.

---

# Package Management

Every package has its own information including its ID, pickup location, destination, priority, current status, and the robot assigned to it.

A package moves through several stages during the simulation:

- Waiting
- Assigned
- Picked Up
- Delivered

Packages are generated dynamically while the simulation is running, making the warehouse continuously active instead of stopping after delivering a fixed number of packages.

---

# Battery Management

Each robot contains its own battery object.

The battery level decreases every time the robot moves.

Before starting or continuing a task, the robot checks whether the remaining battery is enough to safely reach the nearest charging station. If the battery becomes too low, the robot leaves its current package, travels to the charging station, recharges until the battery becomes full, and then becomes available again.

This behavior makes the simulation more realistic because robots never continue working with insufficient battery.

---

# Task Scheduler

A centralized scheduler is responsible for assigning packages to robots.

The scheduler first collects all waiting packages, sorts them according to their priority, and searches for robots that are currently available.

Robots that are charging or have low battery are ignored.

Among the remaining robots, the scheduler selects the nearest robot to the package and assigns the task automatically.

This approach improves efficiency and prevents two robots from attempting to collect the same package.

---

# Collision Avoidance

Since multiple robots move inside the warehouse at the same time, collision avoidance is required.

Each robot checks the positions of the other robots before moving.

If the next cell is occupied, the robot waits or recalculates a new path until it becomes safe to continue.

Dynamic obstacles are also considered during navigation, so robots can react to changes in the environment while the simulation is running.

---

# Graphical User Interface

The project includes a graphical user interface developed using **Pygame**.

The interface allows the user to monitor the entire warehouse in real time and interact with the simulation without modifying the source code.

The sidebar provides several configurable settings, including:

- Warehouse width
- Warehouse height
- Number of static obstacles
- Number of dynamic obstacles
- Number of robots
- Number of initial packages
- Simulation speed
- Path planning algorithm (BFS or A*)

The interface also provides control buttons to:

- Generate a new warehouse
- Start or pause the simulation
- Move one step forward
- Move one step backward

In addition, the interface displays useful simulation information such as the current simulation step, number of assigned tasks, delivered packages, and the battery level of each robot.

---

# Warehouse Configuration

The warehouse is generated automatically according to the parameters selected by the user.

Each generated map contains:

- Outer walls
- Empty cells
- Static obstacles
- Dynamic obstacles
- Charging station
- Delivery station

The generated warehouse can also be saved as a JSON file, making it possible to reuse the same environment later.

---

# Project Structure

```
Project
│
├── assets/
│   ├── Chicken.png
│   ├── Cat.png
│   └── Egg.png
│
├── battery.py
├── environment.py
├── enums.py
├── package.py
├── renderer.py
├── robot.py
├── scheduler.py
├── simulation.py
├── main.py
│
├── warehouse_map.json
│
└── README.md
```

---

# Installation

Clone the repository:

```bash
git clone https://github.com/your-username/Autonomous-Warehouse-Robot.git
```

Move into the project directory:

```bash
cd Autonomous-Warehouse-Robot
```

Install the required package:

```bash
pip install pygame
```

Run the project:

```bash
python main.py
```

---

# Future Improvements

Some possible improvements that can be added in future versions include:

- Additional path planning algorithms such as Dijkstra.
- Communication between robots.
- More advanced scheduling strategies.
- Multiple delivery stations.
- Different robot speeds.
- Better warehouse visualization.
- Performance analysis and statistics.
- Save and load complete simulation states.

---

# Learning Outcomes

Through this project, the following robotics and software engineering concepts were implemented:

- Object-Oriented Programming
- Multi-Agent Systems
- Path Planning
- Task Scheduling
- Collision Avoidance
- Battery Management
- Event-Driven Programming
- Graphical User Interfaces
- JSON File Handling

---

# Author

**Qosai Qwaider**

Artificial Intelligence Engineering Student

University of Palestine

---

# Acknowledgment

This project was developed as the final project for the **Robotics Programming II** course.

The objective of the project is to simulate a fleet of autonomous warehouse robots capable of transporting packages while coordinating tasks, avoiding collisions, managing battery levels, and navigating using different path planning algorithms.

# Notes

This project was implemented completely in Python without using any robotics frameworks such as ROS.

The focus of the project was on software architecture, autonomous robot behavior, task scheduling, path planning, and simulation rather than controlling physical robots.

The warehouse is generated dynamically, allowing the user to create different environments simply by changing the simulation parameters from the graphical interface.

The code follows an object-oriented design where each class has a single responsibility, making the project easier to understand, maintain, and extend.

---

# Project Highlights

Some of the main features implemented in this project include:

- Configurable warehouse environment
- Multiple autonomous robots
- Dynamic package generation
- Intelligent task scheduling
- Priority-based package assignment
- Battery monitoring and charging behavior
- BFS and A* path planning
- Collision avoidance
- Dynamic obstacle handling
- JSON map generation
- Graphical visualization using Pygame
- Interactive simulation controls
- Step-by-step simulation execution

---

# Repository Contents

The repository contains:

- Complete Python source code
- Assets used by the graphical interface
- Generated warehouse JSON file
- Project README
- UML Class Diagram
- Project Report

---

# Conclusion

This project demonstrates the design and implementation of a complete autonomous warehouse simulation using object-oriented programming principles.

The final system combines multiple robotics concepts including autonomous navigation, battery management, task scheduling, collision avoidance, and multi-robot coordination inside a configurable warehouse environment.

The modular design makes it easy to extend the simulator by adding new scheduling algorithms, additional robot behaviors, or more advanced warehouse features in the future.

---

## License

This project was developed for educational purposes as part of the **Robotics Programming II** course.

Feel free to use or modify the code for learning purposes.

---

## Contact

**Qosai Qwaider**

Artificial Intelligence Engineering Student

University of Palestine

GitHub: https://github.com/QosaiQwider

Email: qosaiqwider@gmail