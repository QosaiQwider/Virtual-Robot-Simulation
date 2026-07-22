from enums import Direction
from environment import Environment
from robot import Robot
from simulation import Simulation


def create_initial_data():
    """
    تنشئ الخريطة الافتراضية التي تظهر
    مباشرة عند تشغيل البرنامج.
    """

    # القيم الافتراضية
    width = 10
    height = 10

    num_static = 5
    num_dynamic = 3

    # الحد الأعلى للطرود النشطة بنفس الوقت
    num_packages = 5

    num_robots = 3
    speed = 0.8

    # ---------------------------------
    # Create environment
    # ---------------------------------

    environment = Environment(
        width=width,
        height=height
    )

    environment.generate_random_map(
        num_static=num_static,
        num_dynamic=num_dynamic,
        reserved_cells=num_robots
    )

    # ---------------------------------
    # Create robots
    # ---------------------------------

    robots = []
    robot_positions = []

    for index in range(num_robots):
        position = (
            environment.get_random_empty_position(
                forbidden_positions=robot_positions
            )
        )

        if position is None:
            raise RuntimeError(
                "Not enough empty cells "
                "to create the default robots."
            )

        robot_positions.append(
            position
        )

        x, y = position

        robot = Robot(
            robot_id=f"R{index + 1}",
            x=x,
            y=y,
            direction=Direction.EAST,
            path_algorithm="ASTAR"
        )

        robots.append(
            robot
        )

    # الطرود لا يتم إنشاؤها هنا.
    # ستظهر ديناميكيًا داخل Simulation.
    packages = []

    settings = {
        "width": width,
        "height": height,
        "num_static": num_static,
        "num_dynamic": num_dynamic,
        "num_packages": num_packages,
        "num_robots": num_robots,
        "speed": speed
    }

    return (
        environment,
        robots,
        packages,
        settings
    )


def main():
    try:
        (
            environment,
            robots,
            packages,
            settings
        ) = create_initial_data()

    except (
        ValueError,
        RuntimeError
    ) as error:
        print(
            "Could not start simulation:",
            error
        )
        return

    # حفظ الخريطة الافتراضية في JSON
    try:
        environment.save_map_to_json()

    except OSError as error:
        print(
            "The simulation will continue, "
            "but the initial map could not be saved:",
            error
        )

    simulation = Simulation(
        environment=environment,
        robots=robots,
        packages=packages,
        max_steps=None
    )

    # قيمة Packages تعني الحد الأعلى
    # للطرود النشطة في نفس الوقت.
    simulation.max_active_packages = (
        settings["num_packages"]
    )

    simulation.settings = settings

    simulation.run(
        delay=settings["speed"]
    )


if __name__ == "__main__":
    main()