from enum import Enum
from collections import deque
import random
import time
import pygame


# =========================
# Enums
# =========================

class CellType(Enum):
    EMPTY = 0
    OBSTACLE = 1
    GOAL = 2


class Direction(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


class RobotState(Enum):
    IDLE = 0
    MOVING = 1
    AVOIDING = 2
    FINISHED = 3
    STUCK = 4


# =========================
# Environment
# =========================

class Environment:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.grid = [[CellType.EMPTY for _ in range(width)]
                     for _ in range(height)]

        self.obstacle_positions = []
        self.dynamic_obstacles = []
        self.goal_position = None

    def reset(self):
        self.grid = [[CellType.EMPTY for _ in range(self.width)]
                     for _ in range(self.height)]
        self.obstacle_positions = []
        self.dynamic_obstacles = []
        self.goal_position = None

    def is_within_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_obstacle(self, x, y):
        return self.grid[y][x] == CellType.OBSTACLE

    def is_goal(self, x, y):
        return self.grid[y][x] == CellType.GOAL

    def get_goal_position(self):
        return self.goal_position

    def get_neighbors(self, x, y):
        possible = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)
        ]

        valid_neighbors = []
        for nx, ny in possible:
            if self.is_within_bounds(nx, ny) and not self.is_obstacle(nx, ny):
                valid_neighbors.append((nx, ny))

        return valid_neighbors

    def generate_random_map(self, num_obstacles, start=(0, 0)):
        self.reset()

        count = 0
        while count < num_obstacles:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)

            if self.grid[y][x] == CellType.EMPTY and (x, y) != start:
                self.grid[y][x] = CellType.OBSTACLE
                self.obstacle_positions.append((x, y))
                count += 1

        while True:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)

            if self.grid[y][x] == CellType.EMPTY and (x, y) != start:
                self.grid[y][x] = CellType.GOAL
                self.goal_position = (x, y)
                break

    def choose_dynamic_obstacles(self, num_dynamic):
        if len(self.obstacle_positions) < num_dynamic:
            self.dynamic_obstacles = self.obstacle_positions[:]
        else:
            self.dynamic_obstacles = random.sample(self.obstacle_positions, num_dynamic)

    def move_dynamic_obstacles(self, robot=None):
        if not self.dynamic_obstacles:
            return

        old_dynamic_set = set(self.dynamic_obstacles)
        new_positions = []

        for x, y in self.dynamic_obstacles:
            possible_moves = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]

            random.shuffle(possible_moves)
            moved = False

            for nx, ny in possible_moves:
                if not self.is_within_bounds(nx, ny):
                    continue

                if (nx, ny) == self.goal_position:
                    continue

                if robot and (nx, ny) == (robot.x, robot.y):
                    continue

                if self.grid[ny][nx] != CellType.EMPTY:
                    continue

                # امسح المكان القديم
                self.grid[y][x] = CellType.EMPTY

                # حط العائق بالمكان الجديد
                self.grid[ny][nx] = CellType.OBSTACLE
                new_positions.append((nx, ny))
                moved = True
                break

            if not moved:
                new_positions.append((x, y))

        self.dynamic_obstacles = new_positions

        # تحديث obstacle_positions حتى تضل متوافقة
        static_obstacles = [pos for pos in self.obstacle_positions if pos not in old_dynamic_set]
        self.obstacle_positions = static_obstacles + self.dynamic_obstacles

    # def display(self, robot=None):
    #     for y in range(self.height):
    #         for x in range(self.width):
    #             if robot and robot.x == x and robot.y == y:
    #                 print("R", end=" ")
    #             elif self.grid[y][x] == CellType.OBSTACLE:
    #                 print("#", end=" ")
    #             elif self.grid[y][x] == CellType.GOAL:
    #                 print("G", end=" ")
    #             else:
    #                 print(".", end=" ")
    #         print()
    #     print()


# =========================
# Robot
# =========================

class Robot:
    def __init__(self, x, y, direction=Direction.NORTH):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.direction = direction
        self.state = RobotState.IDLE
        self.path = []

    def turn_left(self):
        self.direction = Direction((self.direction.value - 1) % 4)

    def turn_right(self):
        self.direction = Direction((self.direction.value + 1) % 4)

    def next_position(self):
        dx, dy = 0, 0

        if self.direction == Direction.NORTH:
            dy = -1
        elif self.direction == Direction.SOUTH:
            dy = 1
        elif self.direction == Direction.EAST:
            dx = 1
        elif self.direction == Direction.WEST:
            dx = -1

        return self.x + dx, self.y + dy

    def move_forward(self, environment):
        nx, ny = self.next_position()

        if not environment.is_within_bounds(nx, ny):
            self.state = RobotState.AVOIDING
            return False

        if environment.is_obstacle(nx, ny):
            self.state = RobotState.AVOIDING
            return False

        self.x = nx
        self.y = ny
        self.state = RobotState.MOVING
        return True

    def sense(self, environment):
        nx, ny = self.next_position()

        if not environment.is_within_bounds(nx, ny):
            return "WALL"
        if environment.is_obstacle(nx, ny):
            return "OBSTACLE"
        if environment.is_goal(nx, ny):
            return "GOAL"
        return "CLEAR"

    def find_path_bfs(self, environment):
        start = (self.x, self.y)
        goal = environment.get_goal_position()

        if goal is None:
            return []

        queue = deque([start])
        visited = {start}
        parent = {}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            x, y = current
            for neighbor in environment.get_neighbors(x, y):
                if neighbor in visited:
                    continue

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

        if goal not in visited:
            return []

        path = []
        node = goal

        while node != start:
            path.append(node)
            node = parent[node]

        path.reverse()
        return path

    def update_direction_toward(self, next_x, next_y):
        if next_x > self.x:
            self.direction = Direction.EAST
        elif next_x < self.x:
            self.direction = Direction.WEST
        elif next_y > self.y:
            self.direction = Direction.SOUTH
        elif next_y < self.y:
            self.direction = Direction.NORTH

    def decide(self, sensor_data, environment):
        # إذا أنا أصلًا عالهدف
        if environment.is_goal(self.x, self.y):
            self.state = RobotState.FINISHED
            return

        # إذا ما في path احسب واحد
        if not self.path:
            self.path = self.find_path_bfs(environment)

        # إذا لسا ما في path -> الروبوت عالق
        if not self.path:
            self.state = RobotState.STUCK
            return

        next_x, next_y = self.path[0]

        # إذا الخطوة القادمة صارت obstacle بسبب obstacle متحرك -> أعد التخطيط
        if environment.is_obstacle(next_x, next_y):
            self.path = self.find_path_bfs(environment)

            if not self.path:
                self.state = RobotState.STUCK
                return

            next_x, next_y = self.path[0]

        # حدّث الاتجاه نحو الخطوة القادمة
        self.update_direction_toward(next_x, next_y)

        # استفادة أوضح من السنسور
        if sensor_data in ["WALL", "OBSTACLE"]:
            self.path = self.find_path_bfs(environment)

            if not self.path:
                self.state = RobotState.STUCK
                return

            next_x, next_y = self.path[0]
            self.update_direction_toward(next_x, next_y)

        moved = self.move_forward(environment)

        if moved:
            if self.path and (self.x, self.y) == self.path[0]:
                self.path.pop(0)

            if environment.is_goal(self.x, self.y):
                self.state = RobotState.FINISHED
        else:
            # إذا فشل بالحركة، أعد التخطيط للمرة الجاية
            self.path = self.find_path_bfs(environment)
            if not self.path:
                self.state = RobotState.STUCK


# =========================
# Renderer
# =========================

class Renderer:
    def __init__(self, environment, robot, cell_size=40):
        pygame.init()

        self.environment = environment
        self.robot = robot
        self.cell_size = cell_size

        width = environment.width * cell_size
        height = environment.height * cell_size

        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Virtual Robot Simulation")

        self.Chicken_img = pygame.image.load("assets/Chicken.png").convert_alpha()
        self.Chicken_img = pygame.transform.scale(
            self.Chicken_img,
            (self.cell_size, self.cell_size)
        )
        self.cat_img = pygame.image.load("assets/Cat.png").convert_alpha()
        self.cat_img = pygame.transform.scale(
            self.cat_img,
            (self.cell_size, self.cell_size)
        )

        self.egg_img = pygame.image.load("assets/egg.png").convert_alpha()
        self.egg_img = pygame.transform.scale(
            self.egg_img,
            (self.cell_size, self.cell_size)
        )

    def draw(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        self.screen.fill((30, 30, 30))

        for y in range(self.environment.height):
            for x in range(self.environment.width):
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )

                cell = self.environment.grid[y][x]

                if cell == CellType.EMPTY:
                    pygame.draw.rect(self.screen,(50,120,255),rect)

                elif cell == CellType.OBSTACLE:
                    self.screen.blit(self.cat_img, (x*self.cell_size, y*self.cell_size))

                elif cell == CellType.GOAL:
                    self.screen.blit(self.egg_img, (x*self.cell_size, y*self.cell_size))

                pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)

        # رسم الروبوت
        rx = self.robot.x * self.cell_size
        ry = self.robot.y * self.cell_size

        self.screen.blit(self.Chicken_img, (rx, ry))

        pygame.display.flip()


# =========================
# Simulation
# =========================

class Simulation:
    def __init__(self, environment, robot, max_steps=100):
        self.environment = environment
        self.robot = robot
        self.max_steps = max_steps
        self.current_step = 0
        self.finished_reason = None

    def step(self):
        self.environment.move_dynamic_obstacles(self.robot)

        sensor_data = self.robot.sense(self.environment)
        self.robot.decide(sensor_data, self.environment)

        if self.environment.is_goal(self.robot.x, self.robot.y):
            self.robot.state = RobotState.FINISHED
            self.finished_reason = "goal"
            return False

        if self.robot.state == RobotState.STUCK:
            self.finished_reason = "stuck"
            return False

        self.current_step += 1

        if self.current_step >= self.max_steps:
            self.finished_reason = "max_steps"
            return False

        return True

    def run(self, delay=0.3):
        renderer = Renderer(self.environment, self.robot)

        running = True
        while running:
            renderer.draw()
            running = self.step()
            time.sleep(delay)
            # self.environment.display(self.robot)
            # running = self.step()
            # time.sleep(delay)

        if self.finished_reason == "goal":
            print("Simulation finished: Robot reached the goal.")
        elif self.finished_reason == "stuck":
            print("Simulation finished: Robot is stuck and no path is available.")
        elif self.finished_reason == "max_steps":
            print("Simulation finished: Maximum number of steps reached.")
        else:
            print("Simulation finished.")


# =========================
# Main
# =========================

def main():
    env = Environment(10, 10)
    env.generate_random_map(num_obstacles=8, start=(0, 0))
    env.choose_dynamic_obstacles(num_dynamic=4)

    robot = Robot(0, 0, Direction.EAST)

    sim = Simulation(env, robot, max_steps=100)
    sim.run(delay=0.5)


if __name__ == "__main__":
    main()
