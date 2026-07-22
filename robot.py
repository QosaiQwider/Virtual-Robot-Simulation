from collections import deque
import heapq

from battery import Battery
from enums import Direction, RobotState


class Robot:
    def __init__(
        self,
        robot_id,
        x,
        y,
        direction=Direction.NORTH,
        path_algorithm="BFS"
    ):
        self.robot_id = robot_id

        self.start_x = x
        self.start_y = y

        self.x = x
        self.y = y

        self.direction = direction
        self.state = RobotState.IDLE

        self.path = []
        self.target = None

        self.current_task = None
        self.carried_package = None

        self.battery = Battery()

        # حتى نعرف أن الهدف الحالي هو محطة الشحن
        self.going_to_charge = False
        # خوارزمية تخطيط المسار المستخدمة
        self.path_algorithm = path_algorithm.upper()

        if self.path_algorithm not in [
            "BFS",
            "ASTAR"
        ]:
            self.path_algorithm = "BFS"

    def get_position(self):
        return self.x, self.y

    def turn_left(self):
        self.direction = Direction(
            (self.direction.value - 1) % 4
        )

    def turn_right(self):
        self.direction = Direction(
            (self.direction.value + 1) % 4
        )

    def next_position(self):
        dx = 0
        dy = 0

        if self.direction == Direction.NORTH:
            dy = -1

        elif self.direction == Direction.SOUTH:
            dy = 1

        elif self.direction == Direction.EAST:
            dx = 1

        elif self.direction == Direction.WEST:
            dx = -1

        return self.x + dx, self.y + dy

    def set_target(
        self,
        target,
        environment,
        occupied_positions=None
    ):
        self.target = target
        self.path = []

        if target is None:
            return

        if self.get_position() == target:
            return

    def find_path(
        self,
        environment,
        target,
        occupied_positions=None
    ):
        """
        تختار خوارزمية تخطيط المسار
        حسب إعداد الروبوت.
        """

        if self.path_algorithm == "ASTAR":
            return self.find_path_astar(
                environment,
                target,
                occupied_positions
            )

        return self.find_path_bfs(
            environment,
            target,
            occupied_positions
        )
    
    def calculate_manhattan_distance(
        self,
        position,
        target
    ):
        """
        تحسب Manhattan Distance المستخدمة
        كـHeuristic داخل A*.
        """

        return (
            abs(position[0] - target[0])
            + abs(position[1] - target[1])
        )
    
    def clear_target(self):
        self.target = None
        self.path = []

    def assign_task(self, package, environment):
        """
        تعيين طرد للروبوت.
        الهدف الأول هو مكان استلام الطرد.
        """

        if package is None:
            return False

        if self.state != RobotState.IDLE:
            return False

        if self.current_task is not None:
            return False

        self.current_task = package
        self.carried_package = None

        package.assign_to_robot(self.robot_id)

        self.state = RobotState.MOVING

        self.set_target(
            package.pickup_location,
            environment
        )

        if self.state == RobotState.STUCK:
            package.release()

            self.current_task = None
            self.carried_package = None

            return False

        return True

    def release_task_for_charging(self, environment):
        """
        يترك الروبوت الطرد أو المهمة،
        ثم يتجه إلى أقرب محطة شحن.
        """

        if self.current_task is not None:

            # إذا كان الروبوت يحمل الطرد،
            # ينزله في موقعه الحالي.
            if self.carried_package is not None:
                self.current_task.release(
                    self.get_position()
                )

            # إذا لم يكن حمله بعد،
            # يرجع الطرد للانتظار في مكانه الأصلي.
            else:
                self.current_task.release()

        self.current_task = None
        self.carried_package = None
        self.clear_target()

        charging_station = (
            environment.get_nearest_charging_station(
                self.get_position()
            )
        )

        if charging_station is None:
            self.clear_target()
            self.state = RobotState.STUCK
            return False

        self.going_to_charge = True
        self.state = RobotState.MOVING

        self.set_target(
            charging_station,
            environment
        )

        return self.state != RobotState.STUCK

    def move_forward(
        self,
        environment,
        occupied_positions=None
    ):
        occupied_positions = set(
            occupied_positions or []
        )

        if self.battery.is_empty():
            self.state = RobotState.STUCK
            return False

        next_x, next_y = self.next_position()

        if not environment.is_within_bounds(
            next_x,
            next_y
        ):
            self.state = RobotState.WAITING
            return False

        if environment.is_obstacle(
            next_x,
            next_y
        ):
            self.state = RobotState.WAITING
            return False

        if (next_x, next_y) in occupied_positions:
            self.state = RobotState.WAITING
            return False

        self.x = next_x
        self.y = next_y

        # كل حركة تنقص البطارية.
        self.battery.consume()

        return True 

    def find_path_bfs(
        self,
        environment,
        target,
        occupied_positions=None
    ):
        start = self.get_position()
        goal = target

        occupied_positions = set(
            occupied_positions or []
        )

        if goal is None:
            return []

        if start == goal:
            return []

        queue = deque([start])
        visited = {start}
        parent = {}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            current_x, current_y = current

            neighbors = environment.get_neighbors(
                current_x,
                current_y
            )

            for neighbor in neighbors:
                if neighbor in visited:
                    continue

                if (
                    neighbor in occupied_positions
                    and neighbor != goal
                ):
                    continue

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

        if goal not in visited:
            return []

        path = []
        current = goal

        while current != start:
            path.append(current)
            current = parent[current]

        path.reverse()

        return path
    def find_path_astar(
        self,
        environment,
        target,
        occupied_positions=None
    ):
        """
        إيجاد أقصر مسار باستخدام
        خوارزمية A*.
        """

        start = self.get_position()
        goal = target

        occupied_positions = set(
            occupied_positions or []
        )

        if goal is None:
            return []

        if start == goal:
            return []

        open_set = []

        heapq.heappush(
            open_set,
            (
                self.calculate_manhattan_distance(
                    start,
                    goal
                ),
                0,
                start
            )
        )

        parent = {}

        g_cost = {
            start: 0
        }

        visited = set()

        while open_set:

            (
                current_f,
                current_g,
                current
            ) = heapq.heappop(
                open_set
            )

            if current in visited:
                continue

            visited.add(current)

            if current == goal:
                break

            current_x, current_y = current

            neighbors = environment.get_neighbors(
                current_x,
                current_y
            )

            for neighbor in neighbors:

                if (
                    neighbor in occupied_positions
                    and neighbor != goal
                ):
                    continue

                new_g = (
                    g_cost[current] + 1
                )

                if (
                    neighbor not in g_cost
                    or new_g < g_cost[neighbor]
                ):

                    g_cost[neighbor] = new_g

                    heuristic = (
                        self.calculate_manhattan_distance(
                            neighbor,
                            goal
                        )
                    )

                    f_cost = (
                        new_g + heuristic
                    )

                    parent[neighbor] = current

                    heapq.heappush(
                        open_set,
                        (
                            f_cost,
                            new_g,
                            neighbor
                        )
                    )

        if goal not in g_cost:
            return []

        path = []

        current = goal

        while current != start:

            path.append(current)

            if current not in parent:
                return []

            current = parent[current]

        path.reverse()

        return path
    def update_direction_toward(
        self,
        next_x,
        next_y
    ):
        if next_x > self.x:
            self.direction = Direction.EAST

        elif next_x < self.x:
            self.direction = Direction.WEST

        elif next_y > self.y:
            self.direction = Direction.SOUTH

        elif next_y < self.y:
            self.direction = Direction.NORTH

    def has_reached_target(self):
        return (
            self.target is not None
            and self.get_position() == self.target
        )

    def plan_path(
        self,
        environment,
        occupied_positions=None
    ):
        if self.target is None:
            self.path = []
            return False

        if self.has_reached_target():
            self.path = []
            return True

        self.path = self.find_path(
            environment,
            self.target,
            occupied_positions
        )

        if not self.path:
            if self.going_to_charge:
                self.state = RobotState.WAITING
            else:
                self.state = RobotState.STUCK

            return False

        return True

    def handle_reached_target(self, environment):
        """
        تحدد ما يفعله الروبوت بعد وصوله للهدف.
        """

        # وصل إلى محطة الشحن
        if self.going_to_charge:
            x, y = self.get_position()

            if environment.is_charging_station(x, y):
                self.path = []
                self.state = RobotState.CHARGING
                return

            # حماية احتياطية إذا الهدف لم يكن محطة شحن
            self.state = RobotState.STUCK
            return

        if self.current_task is None:
            self.clear_target()
            self.state = RobotState.IDLE
            return

        # وصل إلى مكان استلام الطرد
        if (
            self.current_task.is_assigned()
            and self.get_position()
            == self.current_task.pickup_location
        ):
            self.state = RobotState.LOADING

            self.current_task.pick_up()
            self.carried_package = self.current_task

            self.state = RobotState.DELIVERING

            self.set_target(
                self.current_task.destination,
                environment
            )

            return

        # وصل إلى مكان التسليم
        if (
            self.current_task.is_picked_up()
            and self.get_position()
            == self.current_task.destination
        ):
            self.current_task.deliver()

            self.carried_package = None
            self.current_task = None

            # بعد التسليم يترك محطة التسليم
            idle_position = environment.get_random_empty_position(
                forbidden_positions=[self.get_position()]
            )

            if idle_position is not None:
                self.set_target(
                    idle_position,
                    environment
                )
                self.state = RobotState.MOVING
            else:
                self.clear_target()
                self.state = RobotState.IDLE

    def charge_battery(self, environment):
        """
        تشحن البطارية فقط إذا كان الروبوت
        داخل خلية محطة الشحن.
        """

        x, y = self.get_position()

        # ممنوع الشحن خارج المربع الأصفر
        if not environment.is_charging_station(x, y):
            self.state = RobotState.WAITING
            return False

        self.state = RobotState.CHARGING
        self.battery.charge()

        # إذا اكتمل الشحن يرجع الروبوت متاحًا
        if self.battery.is_full():
            self.going_to_charge = False

            self.clear_target()
            self.state = RobotState.IDLE

        return True

    def move_one_step(
        self,
        environment,
        occupied_positions=None
    ):
        occupied_positions = set(
            occupied_positions or []
        )

        occupied_positions.discard(
            self.get_position()
        )

        # إذا الروبوت يشحن حاليًا
        if self.state == RobotState.CHARGING:
            return self.charge_battery(environment)

        # افحص الحاجة للشحن فقط إذا مش رايح للشاحن أصلًا
        if not self.going_to_charge:
            charging_station = (
                environment.get_nearest_charging_station(
                    self.get_position()
                )
            )

            if charging_station is None:
                self.state = RobotState.STUCK
                return False

            path_to_charger = self.find_path_bfs(
                environment,
                charging_station
            )

            if self.get_position() == charging_station:
                distance_to_charger = 0

            elif path_to_charger:
                distance_to_charger = len(path_to_charger)

            else:
                self.state = RobotState.STUCK
                return False

            if self.battery.needs_charging(
                distance_to_charger
            ):
                charging_mode_started = (
                    self.release_task_for_charging(
                        environment
                    )
                )

                if not charging_mode_started:
                    return False

        # إذا ما عنده هدف
        if self.target is None:
            self.state = RobotState.IDLE
            return False

        # إذا وصل الهدف
        if self.has_reached_target():
            self.handle_reached_target(environment)
            return True

        # إذا ما في مسار، احسب مسار
        if not self.path:
            path_found = self.plan_path(
                environment,
                occupied_positions
            )

            if not path_found:
                return False

        next_x, next_y = self.path[0]

        # إذا ظهر عائق أو روبوت أمامه
        if (
            environment.is_obstacle(next_x, next_y)
            or (next_x, next_y) in occupied_positions
        ):
            self.state = RobotState.WAITING

            path_found = self.plan_path(
                environment,
                occupied_positions
            )

            if not path_found:
                return False

            if not self.path:
                return False

            next_x, next_y = self.path[0]

        self.update_direction_toward(
            next_x,
            next_y
        )

        moved = self.move_forward(
            environment,
            occupied_positions
        )

        if not moved:
            self.plan_path(
                environment,
                occupied_positions
            )
            return False

        if (
            self.path
            and self.get_position() == self.path[0]
        ):
            self.path.pop(0)

        if self.going_to_charge:
            self.state = RobotState.MOVING

        elif self.carried_package is not None:
            self.state = RobotState.DELIVERING

        else:
            self.state = RobotState.MOVING

        if self.has_reached_target():
            self.handle_reached_target(environment)

        return True