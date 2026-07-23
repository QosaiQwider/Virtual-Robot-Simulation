import pygame
import tkinter as tk

from enums import CellType


class InputBox:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        default_value
    ):
        self.rect = pygame.Rect(
            x,
            y,
            width,
            height
        )

        self.text = str(default_value)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(
                event.pos
            )

        if (
            event.type == pygame.KEYDOWN
            and self.active
        ):
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]

            elif event.key == pygame.K_RETURN:
                self.active = False

            else:
                if (
                    event.unicode.isdigit()
                    or event.unicode == "."
                ):
                    self.text += event.unicode

    def get_integer(self, minimum=0):
        try:
            value = int(self.text)

            if value < minimum:
                return minimum

            return value

        except ValueError:
            return minimum

    def get_float(self, minimum=0.1):
        try:
            value = float(self.text)

            if value < minimum:
                return minimum

            return value

        except ValueError:
            return minimum

    def draw(self, screen, font):
        if self.active:
            border_color = (40, 120, 220)
        else:
            border_color = (80, 80, 80)

        pygame.draw.rect(
            screen,
            (255, 255, 255),
            self.rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            border_color,
            self.rect,
            2,
            border_radius=5
        )

        text_surface = font.render(
            self.text,
            True,
            (20, 20, 20)
        )

        screen.blit(
            text_surface,
            (
                self.rect.x + 8,
                self.rect.y + 7
            )
        )

class Dropdown:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        options,
        default_option
    ):
        self.rect = pygame.Rect(
            x,
            y,
            width,
            height
        )

        self.options = options

        if default_option in options:
            self.selected_option = default_option
        else:
            self.selected_option = options[0]

        self.is_open = False

    def handle_event(self, event):
        """
        تفتح القائمة وتحدد الخيار الذي ضغطه المستخدم.
        """

        if event.type != pygame.MOUSEBUTTONDOWN:
            return False

        mouse_position = event.pos

        # الضغط على الصندوق الرئيسي
        if self.rect.collidepoint(mouse_position):
            self.is_open = not self.is_open
            return True

        # إذا القائمة مفتوحة، افحص الخيارات
        if self.is_open:
            for index, option in enumerate(
                self.options
            ):
                option_rect = pygame.Rect(
                    self.rect.x,
                    self.rect.bottom
                    + index * self.rect.height,
                    self.rect.width,
                    self.rect.height
                )

                if option_rect.collidepoint(
                    mouse_position
                ):
                    self.selected_option = option
                    self.is_open = False
                    return True

            # ضغط خارج القائمة
            self.is_open = False

        return False

    def get_selected_value(self):
        """
        ترجع القيمة الداخلية التي يستخدمها الكود.
        """

        if self.selected_option == "A*":
            return "ASTAR"

        return "BFS"

    def draw(self, screen, font):
        """
        ترسم الصندوق والقائمة المنسدلة.
        """

        # الصندوق الرئيسي
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            self.rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            (80, 80, 80),
            self.rect,
            2,
            border_radius=5
        )

        selected_text = font.render(
            self.selected_option,
            True,
            (20, 20, 20)
        )

        screen.blit(
            selected_text,
            (
                self.rect.x + 8,
                self.rect.y + 7
            )
        )

        # سهم القائمة
        arrow_text = font.render(
            "v",
            True,
            (30, 30, 30)
        )

        screen.blit(
            arrow_text,
            (
                self.rect.right - 20,
                self.rect.y + 7
            )
        )

        # رسم الخيارات عند فتح القائمة
        if self.is_open:
            for index, option in enumerate(
                self.options
            ):
                option_rect = pygame.Rect(
                    self.rect.x,
                    self.rect.bottom
                    + index * self.rect.height,
                    self.rect.width,
                    self.rect.height
                )

                pygame.draw.rect(
                    screen,
                    (255, 255, 255),
                    option_rect
                )

                pygame.draw.rect(
                    screen,
                    (80, 80, 80),
                    option_rect,
                    1
                )

                option_text = font.render(
                    option,
                    True,
                    (20, 20, 20)
                )

                screen.blit(
                    option_text,
                    (
                        option_rect.x + 8,
                        option_rect.y + 7
                    )
                )
class Renderer:
    def __init__(
        self,
        environment,
        robots,
        packages=None,
        cell_size=45,
        sidebar_width=520
    ):
        pygame.init()

        self.environment = environment
        self.robots = robots

        if packages is None:
            self.packages = []
        else:
            self.packages = packages

        self.cell_size = cell_size
        self.sidebar_width = sidebar_width

        self.title_font = pygame.font.SysFont(
            "arial",
            22,
            bold=True
        )

        self.font = pygame.font.SysFont(
            "arial",
            17,
            bold=True
        )

        self.small_font = pygame.font.SysFont(
            "arial",
            15
        )
        self.comparison_results = None
        self.comparison_message = ""

        self.create_window()
        self.load_images()
        self.create_controls()

        pygame.display.set_caption(
            "Autonomous Farm Robot Simulation"
        )

    def load_images(self):
        self.chicken_img = pygame.image.load(
            "assets/Chicken.png"
        ).convert_alpha()

        self.chicken_img = pygame.transform.scale(
            self.chicken_img,
            (
                self.cell_size,
                self.cell_size
            )
        )

        self.cat_img = pygame.image.load(
            "assets/Cat.png"
        ).convert_alpha()

        self.cat_img = pygame.transform.scale(
            self.cat_img,
            (
                self.cell_size,
                self.cell_size
            )
        )

        self.egg_img = pygame.image.load(
            "assets/egg.png"
        ).convert_alpha()

        self.egg_img = pygame.transform.scale(
            self.egg_img,
            (
                self.cell_size,
                self.cell_size
            )
        )

    def create_window(self):
        self.grid_width = (
            self.environment.width
            * self.cell_size
        )

        self.grid_height = (
            self.environment.height
            * self.cell_size
        )

        self.sidebar_x = self.grid_width

        self.stats_scroll = 0
        self.stats_content_height = 0

        self.screen_width = (
            self.grid_width
            + self.sidebar_width
        )

        self.screen_height = max(
            self.grid_height,
            750
        )

        self.screen = pygame.display.set_mode(
            (
                self.screen_width,
                self.screen_height
            )
        )

    def create_controls(self):
        input_x = self.sidebar_x + 205
        input_width = 85
        input_height = 34

        self.input_boxes = {
            "width": InputBox(
                input_x,
                75,
                input_width,
                input_height,
                self.environment.width
            ),

            "height": InputBox(
                input_x,
                120,
                input_width,
                input_height,
                self.environment.height
            ),

            "num_static": InputBox(
                input_x,
                165,
                input_width,
                input_height,
                5
            ),

            "num_dynamic": InputBox(
                input_x,
                210,
                input_width,
                input_height,
                3
            ),

            "num_packages": InputBox(
                input_x,
                255,
                input_width,
                input_height,
                5
            ),

            "num_robots": InputBox(
                input_x,
                300,
                input_width,
                input_height,
                len(self.robots)
            ),

            "speed": InputBox(
                input_x,
                345,
                input_width,
                input_height,
                0.8
            )
        }

        # اختيار خوارزمية تخطيط المسار
        self.path_algorithm_dropdown = Dropdown(
            input_x,
            390,
            input_width,
            input_height,
            options=[
                "BFS",
                "A*"
            ],
            default_option="BFS"
        )

        # زر إنشاء وتشغيل خريطة جديدة
        self.generate_button = pygame.Rect(
            self.sidebar_x + 20,
            450,
            self.sidebar_width - 40,
            45
        )

        # أزرار التحكم بالخطوات
        self.back_button = pygame.Rect(
            self.sidebar_x + 20,
            520,
            80,
            45
        )

        self.pause_button = pygame.Rect(
            self.sidebar_x + 120,
            520,
            80,
            45
        )

        self.next_button = pygame.Rect(
            self.sidebar_x + 220,
            520,
            80,
            45
        )
        self.compare_button = pygame.Rect(
        self.sidebar_x + 20,
        580,
        self.sidebar_width - 40,
        42
        )

    def update_data(
        self,
        environment,
        robots,
        packages
    ):
        self.environment = environment
        self.robots = robots
        self.packages = packages

    def rebuild_window(self, environment):
        self.environment = environment

        old_values = {}

        for name, input_box in self.input_boxes.items():
            old_values[name] = input_box.text

        self.create_window()
        self.create_controls()

        for name, value in old_values.items():
            if name in self.input_boxes:
                self.input_boxes[name].text = value
    def show_comparison_window(self):
        """
        عرض نتائج مقارنة BFS و A* في نافذة مستقلة.
        """

        popup = tk.Tk()
        popup.title("Algorithm Comparison")
        popup.geometry("700x650")
        popup.resizable(False, False)
        popup.configure(bg="#eeeeee")

        popup.update_idletasks()

        screen_width = popup.winfo_screenwidth()
        screen_height = popup.winfo_screenheight()

        window_width = 700
        window_height = 650

        position_x = (
            screen_width - window_width
        ) // 2

        position_y = (
            screen_height - window_height
        ) // 2

        popup.geometry(
            f"{window_width}x{window_height}"
            f"+{position_x}+{position_y}"
        )

        if self.comparison_results is None:
            title_label = tk.Label(
                popup,
                text="Algorithm Comparison",
                font=("Arial", 18, "bold"),
                bg="#eeeeee"
            )
            title_label.pack(pady=(35, 20))

            message_label = tk.Label(
                popup,
                text=self.comparison_message,
                font=("Arial", 14),
                bg="#eeeeee",
                fg="#b00020"
            )
            message_label.pack(pady=30)

            close_button = tk.Button(
                popup,
                text="Close",
                font=("Arial", 12, "bold"),
                width=14,
                command=popup.destroy
            )
            close_button.pack(pady=20)

            popup.mainloop()
            return

        robot_id = self.comparison_results["robot_id"]
        bfs_results = self.comparison_results["BFS"]
        astar_results = self.comparison_results["ASTAR"]

        title_label = tk.Label(
            popup,
            text=f"{robot_id} - Algorithm Comparison",
            font=("Arial", 18, "bold"),
            bg="#eeeeee"
        )
        title_label.pack(pady=(22, 16))

        table_frame = tk.Frame(
            popup,
            bg="#eeeeee"
        )
        table_frame.pack(
            padx=25,
            pady=10,
            fill="both",
            expand=True
        )

        headers = [
            "Metric",
            "BFS",
            "A*"
        ]

        for column, header in enumerate(headers):
            label = tk.Label(
                table_frame,
                text=header,
                font=("Arial", 13, "bold"),
                bg="#6a4bb3" if column else "#dddddd",
                fg="white" if column else "black",
                relief="solid",
                borderwidth=1,
                width=18,
                height=2
            )
            label.grid(
                row=0,
                column=column,
                sticky="nsew"
            )

        rows = [
            (
                "Planning Operations",
                bfs_results["plans_count"],
                astar_results["plans_count"]
            ),
            (
                "Total Path Length",
                bfs_results["total_path_length"],
                astar_results["total_path_length"]
            ),
            (
                "Average Path Length",
                f"{bfs_results['average_path_length']:.2f}",
                f"{astar_results['average_path_length']:.2f}"
            ),
            (
                "Total Nodes Expanded",
                bfs_results["total_nodes_expanded"],
                astar_results["total_nodes_expanded"]
            ),
            (
                "Average Nodes Expanded",
                f"{bfs_results['average_nodes_expanded']:.2f}",
                f"{astar_results['average_nodes_expanded']:.2f}"
            ),
            (
                "Total Planning Time",
                (
                    f"{bfs_results['total_planning_time']:.6f} s"
                ),
                (
                    f"{astar_results['total_planning_time']:.6f} s"
                )
            ),
            (
                "Average Planning Time",
                (
                    f"{bfs_results['average_planning_time']:.6f} s"
                ),
                (
                    f"{astar_results['average_planning_time']:.6f} s"
                )
            )
        ]

        for row_index, row_values in enumerate(
            rows,
            start=1
        ):
            for column_index, value in enumerate(
                row_values
            ):
                label = tk.Label(
                    table_frame,
                    text=str(value),
                    font=(
                        "Arial",
                        12,
                        "bold" if column_index == 0 else "normal"
                    ),
                    bg=(
                        "#dddddd"
                        if column_index == 0
                        else "white"
                    ),
                    relief="solid",
                    borderwidth=1,
                    width=18,
                    height=3
                )
                label.grid(
                    row=row_index,
                    column=column_index,
                    sticky="nsew"
                )

        for column in range(3):
            table_frame.grid_columnconfigure(
                column,
                weight=1
            )

        close_button = tk.Button(
            popup,
            text="Close",
            font=("Arial", 12, "bold"),
            width=16,
            bg="#6a4bb3",
            fg="white",
            activebackground="#563d91",
            activeforeground="white",
            command=popup.destroy
        )
        close_button.pack(pady=(5, 22))

        popup.protocol(
            "WM_DELETE_WINDOW",
            popup.destroy
        )

        popup.mainloop()

    def compare_algorithms(self, simulation):
        bfs_totals = {
            "plans_count": 0,
            "total_path_length": 0,
            "total_nodes_expanded": 0,
            "total_planning_time": 0.0
        }

        astar_totals = {
            "plans_count": 0,
            "total_path_length": 0,
            "total_nodes_expanded": 0,
            "total_planning_time": 0.0
        }

        for robot in simulation.robots:
            if not hasattr(
                robot,
                "algorithm_totals"
            ):
                continue

            robot_bfs = robot.algorithm_totals["BFS"]
            robot_astar = robot.algorithm_totals[
                "ASTAR"
            ]

            for key in bfs_totals:
                bfs_totals[key] += robot_bfs[key]
                astar_totals[key] += robot_astar[key]

        if (
            bfs_totals["plans_count"] == 0
            and astar_totals["plans_count"] == 0
        ):
            self.comparison_results = None

            self.comparison_message = (
                "No path-planning operations "
                "have been recorded yet"
            )

            self.show_comparison_window()
            return

        bfs_plans = bfs_totals["plans_count"]
        astar_plans = astar_totals["plans_count"]

        bfs_results = {
            **bfs_totals,
            "average_path_length": (
                bfs_totals["total_path_length"]
                / bfs_plans
                if bfs_plans > 0
                else 0
            ),
            "average_nodes_expanded": (
                bfs_totals["total_nodes_expanded"]
                / bfs_plans
                if bfs_plans > 0
                else 0
            ),
            "average_planning_time": (
                bfs_totals["total_planning_time"]
                / bfs_plans
                if bfs_plans > 0
                else 0
            )
        }

        astar_results = {
            **astar_totals,
            "average_path_length": (
                astar_totals["total_path_length"]
                / astar_plans
                if astar_plans > 0
                else 0
            ),
            "average_nodes_expanded": (
                astar_totals["total_nodes_expanded"]
                / astar_plans
                if astar_plans > 0
                else 0
            ),
            "average_planning_time": (
                astar_totals["total_planning_time"]
                / astar_plans
                if astar_plans > 0
                else 0
            )
        }

        self.comparison_results = {
            "robot_id": "All Robots",
            "BFS": bfs_results,
            "ASTAR": astar_results
        }

        self.comparison_message = (
            "Cumulative comparison from "
            "the beginning of the simulation"
        )

        self.show_comparison_window()

    def handle_events(self, simulation):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            # ==========================
            # Mouse Wheel Scroll
            # ==========================
            if event.type == pygame.MOUSEWHEEL:
                mouse_x, mouse_y = pygame.mouse.get_pos()

                stats_top = 640
                stats_bottom = self.screen_height - 10

                stats_area = pygame.Rect(
                    self.sidebar_x + 10,
                    stats_top,
                    self.sidebar_width - 20,
                    max(0, stats_bottom - stats_top)
                )

                if stats_area.collidepoint(
                    mouse_x,
                    mouse_y
                ):
                    stats_height = stats_area.height

                    self.stats_scroll += event.y * 35

                    minimum_scroll = min(
                        0,
                        stats_height - self.stats_content_height
                    )

                    self.stats_scroll = max(
                        minimum_scroll,
                        min(0, self.stats_scroll)
                    )

            # ==========================
            # Dropdown
            # ==========================
            dropdown_handled = (
                self.path_algorithm_dropdown.handle_event(event)
            )

            if dropdown_handled:
                continue

            # ==========================
            # Input Boxes
            # ==========================
            for input_box in self.input_boxes.values():
                input_box.handle_event(event)

            # ==========================
            # Mouse Clicks
            # ==========================
            if event.type == pygame.MOUSEBUTTONDOWN:

                mouse_position = event.pos

                if self.generate_button.collidepoint(mouse_position):

                    width = self.input_boxes[
                        "width"
                    ].get_integer(5)

                    height = self.input_boxes[
                        "height"
                    ].get_integer(5)

                    num_static = self.input_boxes[
                        "num_static"
                    ].get_integer(0)

                    num_dynamic = self.input_boxes[
                        "num_dynamic"
                    ].get_integer(0)

                    num_packages = self.input_boxes[
                        "num_packages"
                    ].get_integer(1)

                    num_robots = self.input_boxes[
                        "num_robots"
                    ].get_integer(3)

                    speed = self.input_boxes[
                        "speed"
                    ].get_float(0.1)

                    path_algorithm = (
                        self.path_algorithm_dropdown
                        .get_selected_value()
                    )

                    success = simulation.restart_simulation(
                        width=width,
                        height=height,
                        num_static=num_static,
                        num_dynamic=num_dynamic,
                        num_packages=num_packages,
                        num_robots=num_robots,
                        speed=speed,
                        path_algorithm=path_algorithm
                    )

                    if success:
                        self.rebuild_window(
                            simulation.environment
                        )

                        self.update_data(
                            simulation.environment,
                            simulation.robots,
                            simulation.packages
                        )

                elif self.compare_button.collidepoint(
                    mouse_position
                ):
                    self.compare_algorithms(simulation)

                elif self.pause_button.collidepoint(
                    mouse_position
                ):
                    simulation.paused = (
                        not simulation.paused
                    )

                elif self.back_button.collidepoint(
                    mouse_position
                ):
                    simulation.paused = True

                    simulation.go_back_one_step()

                    self.update_data(
                        simulation.environment,
                        simulation.robots,
                        simulation.packages
                    )

                elif self.next_button.collidepoint(
                    mouse_position
                ):
                    simulation.paused = True

                    moved_forward = (
                        simulation.go_forward_one_step()
                    )

                    if not moved_forward:
                        simulation.step()

                    self.update_data(
                        simulation.environment,
                        simulation.robots,
                        simulation.packages
                    )

        return True
    def draw_button(
        self,
        button,
        text,
        background_color
    ):
        pygame.draw.rect(
            self.screen,
            background_color,
            button,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen,
            (30, 30, 30),
            button,
            2,
            border_radius=8
        )

        label = self.font.render(
            text,
            True,
            (255, 255, 255)
        )

        label_rect = label.get_rect(
            center=button.center
        )

        self.screen.blit(
            label,
            label_rect
        )

    def draw_battery_bar(self, robot):
        robot_x = (
            robot.x * self.cell_size
        )

        robot_y = (
            robot.y * self.cell_size
        )

        bar_width = self.cell_size - 8
        bar_height = 7

        bar_x = robot_x + 4
        bar_y = robot_y + 2

        pygame.draw.rect(
            self.screen,
            (50, 50, 50),
            (
                bar_x,
                bar_y,
                bar_width,
                bar_height
            )
        )

        battery_ratio = (
            robot.battery.level
            / robot.battery.max_level
        )

        filled_width = int(
            bar_width * battery_ratio
        )

        if battery_ratio > 0.5:
            battery_color = (
                40,
                200,
                70
            )

        elif battery_ratio > 0.25:
            battery_color = (
                240,
                190,
                40
            )

        else:
            battery_color = (
                220,
                50,
                50
            )

        pygame.draw.rect(
            self.screen,
            battery_color,
            (
                bar_x,
                bar_y,
                filled_width,
                bar_height
            )
        )

        pygame.draw.rect(
            self.screen,
            (0, 0, 0),
            (
                bar_x,
                bar_y,
                bar_width,
                bar_height
            ),
            1
        )

    def draw_grid(self):
        for y in range(
            self.environment.height
        ):
            for x in range(
                self.environment.width
            ):
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )

                cell = (
                    self.environment.grid[y][x]
                )

                if cell == CellType.EMPTY:
                    pygame.draw.rect(
                        self.screen,
                        (80, 170, 90),
                        rect
                    )

                elif cell == CellType.WALL:
                    pygame.draw.rect(
                        self.screen,
                        (120, 80, 45),
                        rect
                    )

                elif cell == CellType.SHELF:
                    pygame.draw.rect(
                        self.screen,
                        (80, 170, 90),
                        rect
                    )

                    self.screen.blit(
                        self.cat_img,
                        (
                            x * self.cell_size,
                            y * self.cell_size
                        )
                    )

                elif (
                    cell
                    == CellType.CHARGING_STATION
                ):
                    pygame.draw.rect(
                        self.screen,
                        (255, 215, 60),
                        rect
                    )

                elif (
                    cell
                    == CellType.LOADING_STATION
                ):
                    pygame.draw.rect(
                        self.screen,
                        (235, 235, 235),
                        rect
                    )

                elif (
                    cell
                    == CellType.DELIVERY_STATION
                ):
                    pygame.draw.rect(
                        self.screen,
                        (70, 130, 220),
                        rect
                    )

                pygame.draw.rect(
                    self.screen,
                    (0, 0, 0),
                    rect,
                    1
                )

    def draw_dynamic_obstacles(self):
        for x, y in (
            self.environment.dynamic_obstacles
        ):
            self.screen.blit(
                self.cat_img,
                (
                    x * self.cell_size,
                    y * self.cell_size
                )
            )

    def draw_packages(self):
        for package in self.packages:
            if package.status in [
                "WAITING",
                "ASSIGNED"
            ]:
                package_x, package_y = (
                    package.pickup_location
                )

                self.screen.blit(
                    self.egg_img,
                    (
                        package_x
                        * self.cell_size,

                        package_y
                        * self.cell_size
                    )
                )

    def draw_robots(self):
        for robot in self.robots:
            robot_x = (
                robot.x * self.cell_size
            )

            robot_y = (
                robot.y * self.cell_size
            )

            self.screen.blit(
                self.chicken_img,
                (
                    robot_x,
                    robot_y
                )
            )

            self.draw_battery_bar(robot)

            robot_label = self.small_font.render(
                robot.robot_id,
                True,
                (0, 0, 0)
            )

            self.screen.blit(
                robot_label,
                (
                    robot_x + 3,
                    robot_y
                    + self.cell_size
                    - 18
                )
            )

    def draw_sidebar(self, simulation):
        # ----------------------------
        # Sidebar background
        # ----------------------------

        sidebar_rect = pygame.Rect(
            self.sidebar_x,
            0,
            self.sidebar_width,
            self.screen_height
        )

        pygame.draw.rect(
            self.screen,
            (235, 235, 235),
            sidebar_rect
        )

        # ----------------------------
        # Title
        # ----------------------------

        title = self.title_font.render(
            "Simulation Settings",
            True,
            (20, 20, 20)
        )

        title_rect = title.get_rect(
            center=(
                self.sidebar_x
                + self.sidebar_width // 2,
                35
            )
        )

        self.screen.blit(
            title,
            title_rect
        )

        # ----------------------------
        # Input labels and boxes
        # ----------------------------

        labels = [
            (
                "Grid Width",
                "width",
                75
            ),
            (
                "Grid Height",
                "height",
                120
            ),
            (
                "Static Cats",
                "num_static",
                165
            ),
            (
                "Dynamic Cats",
                "num_dynamic",
                210
            ),
            (
                "Packages",
                "num_packages",
                255
            ),
            (
                "Robots",
                "num_robots",
                300
            ),
            (
                "Speed",
                "speed",
                345
            )
        ]

        for label_text, box_name, y in labels:
            label = self.small_font.render(
                label_text,
                True,
                (30, 30, 30)
            )

            self.screen.blit(
                label,
                (
                    self.sidebar_x + 20,
                    y + 8
                )
            )

            self.input_boxes[
                box_name
            ].draw(
                self.screen,
                self.small_font
            )

        # ----------------------------
        # Path planner dropdown
        # ----------------------------

        path_label = self.small_font.render(
            "Path Planner",
            True,
            (30, 30, 30)
        )

        self.screen.blit(
            path_label,
            (
                self.sidebar_x + 20,
                398
            )
        )

        self.path_algorithm_dropdown.draw(
            self.screen,
            self.small_font
        )

        # ----------------------------
        # Buttons
        # ----------------------------

        self.draw_button(
            self.generate_button,
            "GENERATE & RUN",
            (40, 160, 70)
        )

        self.draw_button(
            self.back_button,
            "<",
            (70, 110, 190)
        )

        pause_text = (
            "RUN"
            if simulation.paused
            else "PAUSE"
        )

        self.draw_button(
            self.pause_button,
            pause_text,
            (190, 130, 50)
        )

        self.draw_button(
            self.next_button,
            ">",
            (70, 110, 190)
        )
        self.draw_button(
            self.compare_button,
            "COMPARE ALGORITHMS",
            (105, 75, 175)
        )
        # ----------------------------
        # Count packages
        # ----------------------------

        delivered_packages = 0
        active_packages = 0

        for package in simulation.packages:
            if package.is_delivered():
                delivered_packages += 1
            else:
                active_packages += 1

        # ----------------------------
        # Information lines
        # ----------------------------

        information = [
            f"Step: {simulation.current_step}",
            (
                "Assignments: "
                f"{simulation.scheduler.total_assignments}"
            ),
            (
                "Active Packages: "
                f"{active_packages}"
            ),
            (
                "Delivered: "
                f"{delivered_packages}"
            )
        ]
        information.append("")
        # ----------------------------
        # Scrollable statistics area
        # ----------------------------

        stats_top = 640
        stats_bottom = self.screen_height - 10

        stats_width = self.sidebar_width - 20

        stats_height = max(
            0,
            stats_bottom - stats_top
        )

        stats_area = pygame.Rect(
            self.sidebar_x + 10,
            stats_top,
            stats_width,
            stats_height
        )

        # خلفية منطقة المعلومات
        pygame.draw.rect(
            self.screen,
            (235, 235, 235),
            stats_area
        )

        # خط فاصل
        pygame.draw.line(
            self.screen,
            (180, 180, 180),
            (
                self.sidebar_x + 15,
                stats_top - 8
            ),
            (
                self.sidebar_x
                + self.sidebar_width
                - 15,
                stats_top - 8
            ),
            1
        )

        line_height = 24

        self.stats_content_height = (
            len(information)
            * line_height
            + 10
        )

        minimum_scroll = min(
            0,
            stats_height
            - self.stats_content_height
        )

        # منع السكرول من تجاوز البداية أو النهاية
        self.stats_scroll = max(
            minimum_scroll,
            min(
                0,
                self.stats_scroll
            )
        )

        # قص الرسم داخل منطقة المعلومات فقط
        old_clip = self.screen.get_clip()

        self.screen.set_clip(
            stats_area
        )

        status_y = (
            stats_top
            + 5
            + self.stats_scroll
        )

        for line in information:
            text = self.small_font.render(
                line,
                True,
                (30, 30, 30)
            )

            self.screen.blit(
                text,
                (
                    self.sidebar_x + 20,
                    status_y
                )
            )

            status_y += line_height

        # إعادة منطقة الرسم لطبيعتها
        self.screen.set_clip(
            old_clip
        )

        # ----------------------------
        # Scroll bar
        # ----------------------------

        if (
            self.stats_content_height
            > stats_height
            and stats_height > 0
        ):
            track_x = (
                self.sidebar_x
                + self.sidebar_width
                - 9
            )

            pygame.draw.rect(
                self.screen,
                (205, 205, 205),
                (
                    track_x,
                    stats_top,
                    5,
                    stats_height
                ),
                border_radius=3
            )

            scroll_bar_height = max(
                25,
                int(
                    stats_height
                    * stats_height
                    / self.stats_content_height
                )
            )

            scroll_range = (
                self.stats_content_height
                - stats_height
            )

            if scroll_range > 0:
                scroll_ratio = (
                    -self.stats_scroll
                    / scroll_range
                )
            else:
                scroll_ratio = 0

            scroll_bar_y = (
                stats_top
                + int(
                    scroll_ratio
                    * (
                        stats_height
                        - scroll_bar_height
                    )
                )
            )

            pygame.draw.rect(
                self.screen,
                (110, 110, 110),
                (
                    track_x,
                    scroll_bar_y,
                    5,
                    scroll_bar_height
                ),
                border_radius=3
            )

        # ----------------------------
        # Draw dropdown last
        # ----------------------------

        if self.path_algorithm_dropdown.is_open:
            self.path_algorithm_dropdown.draw(
                self.screen,
                self.small_font
            )
    def draw(self, simulation):
        self.screen.fill(
            (30, 30, 30)
        )

        self.draw_grid()
        self.draw_dynamic_obstacles()
        self.draw_packages()
        self.draw_robots()
        self.draw_sidebar(simulation)

        pygame.display.flip()