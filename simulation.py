import copy
import random

import pygame

from enums import Direction
from environment import Environment
from package import Package
from renderer import Renderer
from robot import Robot
from scheduler import Scheduler


class Simulation:
    def __init__(
        self,
        environment,
        robots,
        packages=None,
        max_steps=None
    ):
        self.environment = environment
        self.robots = robots

        if packages is None:
            self.packages = []
        else:
            self.packages = packages

        # المحاكاة غير نهائية حاليًا.
        # المتغير موجود فقط للتوافق مع main.py.
        self.max_steps = max_steps

        self.current_step = 0
        self.finished_reason = None
        self.simulation_finished = False

        self.scheduler = Scheduler()

        # تبدأ المحاكاة متوقفة.
        self.paused = True

        # عدد الثواني بين كل حركة للروبوتات.
        self.movement_delay = 0.8

        # ---------------------------------
        # Dynamic package generation
        # ---------------------------------

        # طرد جديد كل ثانيتين.
        self.package_spawn_interval = 2.0

        self.last_package_spawn_time = (
            pygame.time.get_ticks()
        )

        self.next_package_id = (
            len(self.packages) + 1
        )

        # الحد الأعلى للطرود غير المسلمة
        # الموجودة في الوقت نفسه.
        self.max_active_packages = 5

        # ---------------------------------
        # History
        # ---------------------------------

        self.history = []
        self.history_index = -1

        # منع استهلاك الذاكرة بشكل غير نهائي.
        self.max_history_size = 300

    # =================================================
    # Robot positions
    # =================================================

    def get_robot_positions(self):
        positions = []

        for robot in self.robots:
            positions.append(
                robot.get_position()
            )

        return positions

    def get_other_robot_positions(
        self,
        current_robot
    ):
        occupied_positions = []

        for robot in self.robots:
            if (
                robot.robot_id
                == current_robot.robot_id
            ):
                continue

            occupied_positions.append(
                robot.get_position()
            )

        return occupied_positions

    # =================================================
    # Package information
    # =================================================

    def get_active_package_count(self):
        """
        تحسب عدد الطرود التي لم يتم تسليمها.
        """

        active_count = 0

        for package in self.packages:
            if package.status != "DELIVERED":
                active_count += 1

        return active_count

    def get_delivered_package_count(self):
        """
        تحسب العدد الكلي للطرود المسلمة.
        """

        delivered_count = 0

        for package in self.packages:
            if package.status == "DELIVERED":
                delivered_count += 1

        return delivered_count

    def generate_random_package(self):
        """
        تنشئ طردًا جديدًا في خلية عشوائية فارغة.

        يتم إيقاف التوليد مؤقتًا إذا وصل عدد
        الطرود النشطة إلى الحد الأعلى.
        """

        if (
            self.get_active_package_count()
            >= self.max_active_packages
        ):
            return False

        if not (
            self.environment
            .delivery_station_positions
        ):
            print(
                "Cannot generate a package: "
                "no delivery station exists."
            )
            return False

        forbidden_positions = []

        # ممنوع ظهور الطرد فوق روبوت.
        for robot in self.robots:
            forbidden_positions.append(
                robot.get_position()
            )

        # ممنوع ظهور طرد فوق طرد نشط آخر.
        for package in self.packages:
            if package.status != "DELIVERED":
                forbidden_positions.append(
                    package.pickup_location
                )

        pickup_position = (
            self.environment
            .get_random_empty_position(
                forbidden_positions=(
                    forbidden_positions
                )
            )
        )

        if pickup_position is None:
            return False

        delivery_position = (
            self.environment
            .delivery_station_positions[0]
        )

        package = Package(
            package_id=(
                f"P{self.next_package_id}"
            ),
            pickup_location=pickup_position,
            destination=delivery_position,
            priority=random.randint(1, 3)
        )

        self.packages.append(package)

        print(
            package.package_id,
            "generated at",
            pickup_position,
            "| Priority:",
            package.priority
        )

        self.next_package_id += 1

        return True

    # =================================================
    # Scheduler output
    # =================================================

    def print_new_assignments(
        self,
        assignments
    ):
        for package_id, robot_id in assignments:
            print(
                package_id,
                "assigned to",
                robot_id
            )

    # =================================================
    # History
    # =================================================

    def save_state(self):
        """
        تحفظ الحالة الحالية للرجوع والتقدم.
        """

        # إذا رجع المستخدم للخلف ثم نفذ خطوة جديدة،
        # نحذف الحالات التي كانت بعد الحالة الحالية.
        if (
            self.history_index
            < len(self.history) - 1
        ):
            self.history = self.history[
                :self.history_index + 1
            ]

        state = {
            "environment": copy.deepcopy(
                self.environment
            ),

            "robots": copy.deepcopy(
                self.robots
            ),

            "packages": copy.deepcopy(
                self.packages
            ),

            "current_step": self.current_step,

            "total_assignments": (
                self.scheduler.total_assignments
            ),

            "next_package_id": (
                self.next_package_id
            ),

            "max_active_packages": (
                self.max_active_packages
            ),

            "package_spawn_interval": (
                self.package_spawn_interval
            ),

            "movement_delay": (
                self.movement_delay
            )
        }

        self.history.append(state)

        # لأن المحاكاة غير نهائية، لا نحتفظ
        # بعدد غير محدود من النسخ العميقة.
        if len(self.history) > self.max_history_size:
            self.history.pop(0)

        self.history_index = (
            len(self.history) - 1
        )

    def restore_state(self, state):
        """
        تعيد المحاكاة إلى حالة محفوظة.
        """

        self.environment = copy.deepcopy(
            state["environment"]
        )

        self.robots = copy.deepcopy(
            state["robots"]
        )

        self.packages = copy.deepcopy(
            state["packages"]
        )

        self.current_step = state[
            "current_step"
        ]

        self.scheduler.total_assignments = (
            state["total_assignments"]
        )

        self.next_package_id = (
            state["next_package_id"]
        )

        self.max_active_packages = (
            state["max_active_packages"]
        )

        self.package_spawn_interval = (
            state["package_spawn_interval"]
        )

        self.movement_delay = (
            state["movement_delay"]
        )

        self.simulation_finished = False
        self.finished_reason = None

        # إعادة ضبط المؤقت حتى لا ينزل طرد
        # مباشرة بعد الرجوع.
        self.last_package_spawn_time = (
            pygame.time.get_ticks()
        )

    def go_back_one_step(self):
        """
        ترجع إلى الحالة السابقة.
        """

        if self.history_index <= 0:
            return False

        self.history_index -= 1

        state = self.history[
            self.history_index
        ]

        self.restore_state(state)

        return True

    def go_forward_one_step(self):
        """
        تتقدم إلى حالة محفوظة لاحقة.
        """

        if (
            self.history_index
            >= len(self.history) - 1
        ):
            return False

        self.history_index += 1

        state = self.history[
            self.history_index
        ]

        self.restore_state(state)

        return True

    # =================================================
    # Restart / Generate new map
    # =================================================

    def restart_simulation(
        self,
        width,
        height,
        num_static,
        num_dynamic,
        num_packages,
        num_robots,
        speed,
        path_algorithm
    ):
        """
        تعيد إنشاء المحاكاة حسب القيم
        الموجودة في الـSidebar.

        num_packages يعني الحد الأعلى
        للطرود النشطة في الوقت نفسه.
        """

        if width < 5 or height < 5:
            print(
                "Grid width and height "
                "must be at least 5."
            )
            return False

        if num_static < 0:
            print(
                "Static obstacles cannot "
                "be negative."
            )
            return False

        if num_dynamic < 0:
            print(
                "Dynamic obstacles cannot "
                "be negative."
            )
            return False

        if num_packages < 1:
            print(
                "Maximum active packages "
                "must be at least 1."
            )
            return False

        if num_robots < 3:
            print(
                "The project requires at "
                "least 3 robots."
            )
            return False

        if speed < 0.1:
            print(
                "Movement delay must be "
                "at least 0.1."
            )
            return False

        internal_cells = (
            (width - 2)
            * (height - 2)
        )

        # الخلايا التي يجب أن تكون متاحة
        # لحظة إنشاء الخريطة:
        #
        # 3 محطات
        # + عوائق ثابتة
        # + عوائق متحركة
        # + روبوتات
        #
        # لا نضيف num_packages لأنها لا تظهر
        # كلها مرة واحدة.
        required_cells = (
            3
            + num_static
            + num_dynamic
            + num_robots
        )

        if required_cells > internal_cells:
            print(
                "The selected grid is too small."
            )

            print(
                "Available internal cells:",
                internal_cells
            )

            print(
                "Required initial cells:",
                required_cells
            )

            return False

        # ---------------------------------
        # Create environment
        # ---------------------------------

        try:
            new_environment = Environment(
                width=width,
                height=height
            )

            new_environment.generate_random_map(
                num_static=num_static,
                num_dynamic=num_dynamic,
                reserved_cells=num_robots
            )

        except ValueError as error:
            print(
                "Could not generate map:",
                error
            )
            return False

        # ---------------------------------
        # Create robots
        # ---------------------------------

        new_robots = []
        robot_positions = []

        for index in range(num_robots):
            position = (
                new_environment
                .get_random_empty_position(
                    forbidden_positions=(
                        robot_positions
                    )
                )
            )

            if position is None:
                print(
                    "Not enough empty cells "
                    "for robots."
                )
                return False

            robot_positions.append(
                position
            )

            x, y = position

            robot = Robot(
                robot_id=f"R{index + 1}",
                x=x,
                y=y,
                direction=Direction.EAST,
                path_algorithm=path_algorithm
            )

            new_robots.append(robot)

        # الطرود لن تظهر دفعة واحدة.
        new_packages = []

        # ---------------------------------
        # Replace old simulation
        # ---------------------------------

        self.environment = new_environment
        self.robots = new_robots
        self.packages = new_packages

        self.current_step = 0
        self.finished_reason = None
        self.simulation_finished = False

        self.scheduler = Scheduler()

        self.movement_delay = speed
        self.path_algorithm = path_algorithm

        self.max_active_packages = (
            num_packages
        )

        self.package_spawn_interval = 2.0

        current_time = (
            pygame.time.get_ticks()
        )

        self.last_package_spawn_time = (
            current_time
        )

        self.next_package_id = 1

        # Generate & Run يبدأ التشغيل مباشرة.
        self.paused = False

        # حذف تاريخ المحاكاة القديمة.
        self.history = []
        self.history_index = -1

        self.save_state()

        # حفظ الخريطة الجديدة تلقائيًا.
        try:
            saved_file = (
                self.environment
                .save_map_to_json()
            )

            print(
                "Generated map saved to:",
                saved_file
            )

        except (
            OSError,
            ValueError
        ) as error:
            # فشل الحفظ لا يوقف المحاكاة نفسها.
            print(
                "Map was generated, but JSON "
                "saving failed:",
                error
            )

        print("\nNew simulation generated.")
        print("Grid:", width, "x", height)
        print("Static obstacles:", num_static)
        print("Dynamic obstacles:", num_dynamic)
        print(
            "Maximum active packages:",
            num_packages
        )
        print("Robots:", num_robots)
        print("Movement delay:", speed)
        print(
            "Package spawn interval:",
            self.package_spawn_interval
        )

        return True

    # =================================================
    # One discrete simulation step
    # =================================================

    def step(self):
        """
        تنفذ خطوة زمنية واحدة:

        1. تحريك العوائق الديناميكية.
        2. توزيع الطرود المنتظرة.
        3. تحريك كل روبوت.
        4. تحديث رقم الخطوة.
        5. حفظ الحالة.
        """

        # منع البسس المتحركة من الحركة
        # فوق الروبوتات أو الطرود النشطة.
        robot_positions = (
            self.get_robot_positions()
        )

        active_package_positions = []

        for package in self.packages:
            if package.status in [
                "WAITING",
                "ASSIGNED"
            ]:
                active_package_positions.append(
                    package.pickup_location
                )

        self.environment.move_dynamic_obstacles(
            robot_positions=robot_positions,
            forbidden_positions=(
                active_package_positions
            )
        )

        # توزيع الطرود المنتظرة.
        assignments = (
            self.scheduler.assign_tasks(
                robots=self.robots,
                packages=self.packages,
                environment=self.environment
            )
        )

        self.print_new_assignments(
            assignments
        )

        # تحريك الروبوتات خطوة واحدة.
        for robot in self.robots:
            occupied_positions = (
                self.get_other_robot_positions(
                    robot
                )
            )

            robot.move_one_step(
                environment=self.environment,
                occupied_positions=(
                    occupied_positions
                )
            )

        self.current_step += 1

        # المحاكاة مستمرة ولا تنتهي
        # بعد تسليم الطرود.
        self.simulation_finished = False
        self.finished_reason = None

        self.save_state()

        return True

    # =================================================
    # Main Pygame loop
    # =================================================

    def run(self, delay=0.8):
        """
        تشغل نافذة Pygame والمحاكاة.
        """

        self.movement_delay = delay

        renderer = Renderer(
            environment=self.environment,
            robots=self.robots,
            packages=self.packages,
            cell_size=55,
            sidebar_width=320
        )

        clock = pygame.time.Clock()

        if not self.history:
            self.save_state()

        running = True

        current_time = (
            pygame.time.get_ticks()
        )

        last_movement_time = (
            current_time
        )

        self.last_package_spawn_time = (
            current_time
        )

        while running:
            running = renderer.handle_events(
                self
            )

            current_time = (
                pygame.time.get_ticks()
            )

            # ---------------------------------
            # Dynamic package generation
            # ---------------------------------

            package_interval_ms = int(
                self.package_spawn_interval
                * 1000
            )

            if (
                not self.paused
                and current_time
                - self.last_package_spawn_time
                >= package_interval_ms
            ):
                package_generated = (
                    self.generate_random_package()
                )

                if package_generated:
                    self.last_package_spawn_time = (
                        current_time
                    )

                    # ظهور طرد جديد يعتبر حالة
                    # يمكن الرجوع إليها.
                    self.save_state()

                else:
                    # إذا فشل التوليد بسبب امتلاء
                    # الحد أو عدم وجود خلية مناسبة،
                    # نعيد المحاولة بعد نصف ثانية.
                    retry_delay = 500

                    self.last_package_spawn_time = (
                        current_time
                        - package_interval_ms
                        + retry_delay
                    )

            # ---------------------------------
            # Robot movement
            # ---------------------------------

            movement_interval_ms = max(
                100,
                int(
                    self.movement_delay
                    * 1000
                )
            )

            if (
                not self.paused
                and current_time
                - last_movement_time
                >= movement_interval_ms
            ):
                self.step()

                last_movement_time = (
                    current_time
                )

            # تحديث مراجع Renderer بعد:
            # - الرجوع
            # - التقدم
            # - إنشاء خريطة جديدة
            # - توليد طرد جديد
            renderer.update_data(
                self.environment,
                self.robots,
                self.packages
            )

            renderer.draw(self)

            clock.tick(60)

        pygame.quit()