from enums import RobotState


class Scheduler:
    def __init__(self):
        # مجموع عمليات تعيين الطرود للروبوتات
        self.total_assignments = 0

    def get_waiting_packages(self, packages):
        """
        ترجع جميع الطرود التي ما زالت
        بانتظار روبوت.
        """

        waiting_packages = []

        for package in packages:
            if package.is_waiting():
                waiting_packages.append(
                    package
                )

        return waiting_packages

    def get_available_robots(
        self,
        robots,
        environment
    ):
        """
        ترجع الروبوتات الجاهزة لاستلام مهام جديدة.

        الروبوت يكون متاحًا إذا:
        - حالته IDLE
        - لا يملك مهمة
        - لا يحمل طردًا
        - غير متجه للشحن
        - بطاريته تكفي للوصول إلى محطة الشحن
        """

        available_robots = []

        for robot in robots:
            if robot.state != RobotState.IDLE:
                continue

            if robot.current_task is not None:
                continue

            if robot.carried_package is not None:
                continue

            if robot.going_to_charge:
                continue

            charging_station = (
                environment
                .get_nearest_charging_station(
                    robot.get_position()
                )
            )

            if charging_station is None:
                continue

            if (
                robot.get_position()
                == charging_station
            ):
                distance_to_charger = 0

            else:
                path_to_charger = (
                    robot.find_path(
                        environment,
                        charging_station
                    )
                )

                if not path_to_charger:
                    continue

                distance_to_charger = len(
                    path_to_charger
                )

            if robot.battery.needs_charging(
                distance_to_charger
            ):
                continue

            available_robots.append(
                robot
            )

        return available_robots

    def find_nearest_robot(
        self,
        available_robots,
        package,
        environment
    ):
        """
        تختار أقرب روبوت للطرد باستخدام
        طول المسار الحقيقي الناتج من BFS.
        """

        nearest_robot = None
        shortest_path_length = None

        for robot in available_robots:
            if (
                robot.get_position()
                == package.pickup_location
            ):
                path_length = 0

            else:
                path = robot.find_path_bfs(
                    environment,
                    package.pickup_location
                )

                if not path:
                    continue

                path_length = len(path)

            if (
                shortest_path_length is None
                or path_length
                < shortest_path_length
            ):
                shortest_path_length = (
                    path_length
                )

                nearest_robot = robot

        return nearest_robot

    def assign_tasks(
        self,
        robots,
        packages,
        environment
    ):
        """
        توزع الطرود على الروبوتات.

        الاستراتيجية المستخدمة:
        1. الطرود الأعلى أولوية أولًا.
        2. اختيار أقرب روبوت متاح.
        3. استبعاد الروبوتات منخفضة البطارية.
        """

        waiting_packages = (
            self.get_waiting_packages(
                packages
            )
        )

        # الأعلى أولوية أولًا.
        # sort في بايثون Stable، لذلك عند تساوي
        # الأولوية يبقى الطرد الأقدم أولًا.
        waiting_packages.sort(
            key=lambda package: (
                package.priority
            ),
            reverse=True
        )

        available_robots = (
            self.get_available_robots(
                robots,
                environment
            )
        )

        assignments = []

        for package in waiting_packages:
            if not available_robots:
                break

            nearest_robot = (
                self.find_nearest_robot(
                    available_robots,
                    package,
                    environment
                )
            )

            if nearest_robot is None:
                continue

            task_assigned = (
                nearest_robot.assign_task(
                    package,
                    environment
                )
            )

            if not task_assigned:
                continue

            assignments.append(
                (
                    package.package_id,
                    nearest_robot.robot_id
                )
            )

            # الروبوت يأخذ مهمة واحدة فقط
            # في نفس دورة الجدولة.
            available_robots.remove(
                nearest_robot
            )

            self.total_assignments += 1

        return assignments