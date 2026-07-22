import json
import os
import random
from datetime import datetime

from enums import CellType


class Environment:
    def __init__(self, width, height):
        if width < 5 or height < 5:
            raise ValueError(
                "Grid width and height must be at least 5."
            )

        self.width = width
        self.height = height

        self.grid = [
            [
                CellType.EMPTY
                for _ in range(self.width)
            ]
            for _ in range(self.height)
        ]

        # الجدران الخارجية
        self.wall_positions = []

        # العوائق الثابتة
        # يتم تمثيلها داخل Grid كـ SHELF
        self.static_obstacles = []

        # العوائق المتحركة
        self.dynamic_obstacles = []

        # المحطات
        self.charging_station_positions = []
        self.loading_station_positions = []
        self.delivery_station_positions = []

    # =================================================
    # Compatibility
    # =================================================

    @property
    def obstacle_positions(self):
        """
        يحافظ على التوافق مع النسخ القديمة
        التي تستخدم obstacle_positions.
        """

        return (
            self.wall_positions
            + self.static_obstacles
        )

    # =================================================
    # Reset
    # =================================================

    def reset(self):
        """
        تمسح الخريطة وجميع العناصر الموجودة فيها.
        """

        self.grid = [
            [
                CellType.EMPTY
                for _ in range(self.width)
            ]
            for _ in range(self.height)
        ]

        self.wall_positions = []
        self.static_obstacles = []
        self.dynamic_obstacles = []

        self.charging_station_positions = []
        self.loading_station_positions = []
        self.delivery_station_positions = []

    # =================================================
    # General checks
    # =================================================

    def is_within_bounds(self, x, y):
        return (
            0 <= x < self.width
            and 0 <= y < self.height
        )

    def is_empty(self, x, y):
        """
        تفحص هل الخلية فارغة ولا تحتوي
        على عائق متحرك.
        """

        if not self.is_within_bounds(x, y):
            return False

        return (
            self.grid[y][x] == CellType.EMPTY
            and (x, y) not in self.dynamic_obstacles
        )

    def is_static_obstacle(self, x, y):
        """
        تفحص الجدران والعوائق الثابتة فقط.
        """

        if not self.is_within_bounds(x, y):
            return True

        return self.grid[y][x] in {
            CellType.WALL,
            CellType.SHELF
        }

    def is_dynamic_obstacle(self, x, y):
        return (
            x,
            y
        ) in self.dynamic_obstacles

    def is_obstacle(self, x, y):
        """
        ترجع True إذا كانت الخلية:

        - خارج حدود الخريطة
        - جدار
        - عائق ثابت
        - عائق متحرك
        """

        if not self.is_within_bounds(x, y):
            return True

        return (
            self.is_static_obstacle(x, y)
            or self.is_dynamic_obstacle(x, y)
        )

    def is_blocked(self, x, y):
        """
        اسم إضافي متوافق مع بعض نسخ Robot.
        """

        return self.is_obstacle(x, y)

    # =================================================
    # Station checks
    # =================================================

    def is_charging_station(self, x, y):
        if not self.is_within_bounds(x, y):
            return False

        return (
            self.grid[y][x]
            == CellType.CHARGING_STATION
        )

    def is_loading_station(self, x, y):
        if not self.is_within_bounds(x, y):
            return False

        return (
            self.grid[y][x]
            == CellType.LOADING_STATION
        )

    def is_delivery_station(self, x, y):
        if not self.is_within_bounds(x, y):
            return False

        return (
            self.grid[y][x]
            == CellType.DELIVERY_STATION
        )

    # =================================================
    # Path-planning helpers
    # =================================================

    def get_neighbors(self, x, y):
        """
        ترجع الخلايا الأربع المجاورة التي يستطيع
        الروبوت التحرك إليها.
        """

        possible_positions = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)
        ]

        valid_neighbors = []

        for nx, ny in possible_positions:
            if not self.is_within_bounds(nx, ny):
                continue

            if self.is_obstacle(nx, ny):
                continue

            valid_neighbors.append(
                (nx, ny)
            )

        return valid_neighbors

    # =================================================
    # Placing cells
    # =================================================

    def place_cell(self, x, y, cell_type):
        """
        تضع خلية ثابتة داخل الخريطة وتسجل موقعها.
        """

        if not isinstance(cell_type, CellType):
            raise ValueError(
                "cell_type must be an instance of CellType."
            )

        if not self.is_within_bounds(x, y):
            raise ValueError(
                f"Position {(x, y)} is outside the map."
            )

        if self.grid[y][x] != CellType.EMPTY:
            raise ValueError(
                f"Position {(x, y)} is already occupied."
            )

        if (x, y) in self.dynamic_obstacles:
            raise ValueError(
                f"Position {(x, y)} contains "
                "a dynamic obstacle."
            )

        self.grid[y][x] = cell_type

        if cell_type == CellType.WALL:
            self.wall_positions.append(
                (x, y)
            )

        elif cell_type == CellType.SHELF:
            self.static_obstacles.append(
                (x, y)
            )

        elif (
            cell_type
            == CellType.CHARGING_STATION
        ):
            self.charging_station_positions.append(
                (x, y)
            )

        elif (
            cell_type
            == CellType.LOADING_STATION
        ):
            self.loading_station_positions.append(
                (x, y)
            )

        elif (
            cell_type
            == CellType.DELIVERY_STATION
        ):
            self.delivery_station_positions.append(
                (x, y)
            )

    # =================================================
    # Map generation
    # =================================================

    def generate_outer_walls(self):
        """
        تنشئ جدرانًا تلقائيًا حول جميع حواف الخريطة.
        """

        # الصف العلوي والسفلي
        for x in range(self.width):
            self.place_cell(
                x,
                0,
                CellType.WALL
            )

            self.place_cell(
                x,
                self.height - 1,
                CellType.WALL
            )

        # العمود الأيسر والأيمن
        # نتجاوز الزوايا لأنها أضيفت سابقًا
        for y in range(1, self.height - 1):
            self.place_cell(
                0,
                y,
                CellType.WALL
            )

            self.place_cell(
                self.width - 1,
                y,
                CellType.WALL
            )

    def get_random_empty_position(
        self,
        forbidden_positions=None
    ):
        """
        ترجع موقعًا عشوائيًا فارغًا داخل الخريطة.

        لا تختار:
        - الجدران
        - المحطات
        - العوائق
        - المواقع المحظورة
        """

        forbidden_positions = set(
            forbidden_positions or []
        )

        available_positions = []

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if not self.is_empty(x, y):
                    continue

                if (x, y) in forbidden_positions:
                    continue

                available_positions.append(
                    (x, y)
                )

        if not available_positions:
            return None

        return random.choice(
            available_positions
        )

    def choose_static_obstacles(
        self,
        num_static,
        forbidden_positions=None,
        robot_positions=None
    ):
        """
        تضع عوائق ثابتة عشوائية.

        robot_positions مدعوم للتوافق
        مع النسخ القديمة.
        """

        if num_static < 0:
            raise ValueError(
                "num_static cannot be negative."
            )

        blocked_positions = set(
            forbidden_positions or []
        )

        blocked_positions.update(
            robot_positions or []
        )

        for _ in range(num_static):
            position = self.get_random_empty_position(
                forbidden_positions=blocked_positions
            )

            if position is None:
                break

            x, y = position

            self.place_cell(
                x,
                y,
                CellType.SHELF
            )

            blocked_positions.add(
                position
            )

    def choose_dynamic_obstacles(
        self,
        num_dynamic,
        forbidden_positions=None,
        robot_positions=None
    ):
        """
        تضع عوائق متحركة عشوائية.
        """

        if num_dynamic < 0:
            raise ValueError(
                "num_dynamic cannot be negative."
            )

        blocked_positions = set(
            forbidden_positions or []
        )

        blocked_positions.update(
            robot_positions or []
        )

        for _ in range(num_dynamic):
            position = self.get_random_empty_position(
                forbidden_positions=blocked_positions
            )

            if position is None:
                break

            self.dynamic_obstacles.append(
                position
            )

            blocked_positions.add(
                position
            )

    def generate_stations(
        self,
        forbidden_positions=None,
        robot_positions=None
    ):
        """
        تنشئ:

        - محطة شحن
        - محطة استلام
        - محطة تسليم
        """

        blocked_positions = set(
            forbidden_positions or []
        )

        blocked_positions.update(
            robot_positions or []
        )

        charging_position = (
            self.get_random_empty_position(
                forbidden_positions=blocked_positions
            )
        )

        if charging_position is None:
            raise ValueError(
                "No empty position is available "
                "for the charging station."
            )

        self.place_cell(
            charging_position[0],
            charging_position[1],
            CellType.CHARGING_STATION
        )

        blocked_positions.add(
            charging_position
        )

        loading_position = (
            self.get_random_empty_position(
                forbidden_positions=blocked_positions
            )
        )

        if loading_position is None:
            raise ValueError(
                "No empty position is available "
                "for the loading station."
            )

        self.place_cell(
            loading_position[0],
            loading_position[1],
            CellType.LOADING_STATION
        )

        blocked_positions.add(
            loading_position
        )

        delivery_position = (
            self.get_random_empty_position(
                forbidden_positions=blocked_positions
            )
        )

        if delivery_position is None:
            raise ValueError(
                "No empty position is available "
                "for the delivery station."
            )

        self.place_cell(
            delivery_position[0],
            delivery_position[1],
            CellType.DELIVERY_STATION
        )

    def validate_map_capacity(
        self,
        num_static,
        num_dynamic,
        reserved_cells=0
    ):
        """
        تفحص هل مساحة الخريطة كافية للعناصر المطلوبة.
        """

        internal_cells = (
            (self.width - 2)
            * (self.height - 2)
        )

        # شحن + تحميل + تسليم
        station_cells = 3

        required_cells = (
            station_cells
            + num_static
            + num_dynamic
            + reserved_cells
        )

        if required_cells > internal_cells:
            raise ValueError(
                "The grid is too small. "
                f"Available internal cells: {internal_cells}. "
                f"Required cells: {required_cells}."
            )

        return True

    def generate_random_map(
        self,
        num_static,
        num_dynamic,
        reserved_cells=0
    ):
        """
        تنشئ خريطة كاملة عشوائية.
        """

        if num_static < 0 or num_dynamic < 0:
            raise ValueError(
                "Obstacle counts cannot be negative."
            )

        self.validate_map_capacity(
            num_static=num_static,
            num_dynamic=num_dynamic,
            reserved_cells=reserved_cells
        )

        self.reset()

        # الجدران الخارجية
        self.generate_outer_walls()

        # المحطات
        self.generate_stations()

        # العوائق الثابتة
        self.choose_static_obstacles(
            num_static=num_static
        )

        # العوائق المتحركة
        self.choose_dynamic_obstacles(
            num_dynamic=num_dynamic
        )

        return True

    # =================================================
    # Dynamic obstacles
    # =================================================

    def move_dynamic_obstacles(
        self,
        robot_positions=None,
        forbidden_positions=None
    ):
        """
        تحرك العوائق الديناميكية خطوة واحدة.

        لا تتحرك فوق:
        - الجدران
        - العوائق الثابتة
        - المحطات
        - الروبوتات
        - عائق ديناميكي آخر
        - المواقع المحظورة
        """

        if not self.dynamic_obstacles:
            return

        robot_positions = set(
            robot_positions or []
        )

        forbidden_positions = set(
            forbidden_positions or []
        )

        old_dynamic_positions = set(
            self.dynamic_obstacles
        )

        new_positions = []
        reserved_positions = set()

        for x, y in self.dynamic_obstacles:
            possible_moves = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]

            random.shuffle(
                possible_moves
            )

            # تبقى في موقعها إذا لم تجد حركة مناسبة
            new_position = (x, y)

            for nx, ny in possible_moves:
                if not self.is_within_bounds(
                    nx,
                    ny
                ):
                    continue

                # تتحرك فقط على EMPTY
                if (
                    self.grid[ny][nx]
                    != CellType.EMPTY
                ):
                    continue

                if (
                    nx,
                    ny
                ) in robot_positions:
                    continue

                if (
                    nx,
                    ny
                ) in forbidden_positions:
                    continue

                # لا تدخل الموقع القديم لبسة أخرى
                if (
                    nx,
                    ny
                ) in old_dynamic_positions:
                    continue

                # لا تختار بستان نفس الموقع الجديد
                if (
                    nx,
                    ny
                ) in reserved_positions:
                    continue

                new_position = (
                    nx,
                    ny
                )

                break

            new_positions.append(
                new_position
            )

            reserved_positions.add(
                new_position
            )

        self.dynamic_obstacles = (
            new_positions
        )

    # =================================================
    # Charging stations
    # =================================================

    def get_nearest_charging_station(
        self,
        position
    ):
        """
        ترجع أقرب محطة شحن حسب Manhattan Distance.
        """

        if not self.charging_station_positions:
            return None

        robot_x, robot_y = position

        return min(
            self.charging_station_positions,
            key=lambda station: (
                abs(station[0] - robot_x)
                + abs(station[1] - robot_y)
            )
        )

    # =================================================
    # JSON helpers
    # =================================================

    @staticmethod
    def _positions_to_json(positions):
        """
        تحول tuples إلى lists لتخزينها في JSON.
        """

        return [
            [x, y]
            for x, y in positions
        ]

    @staticmethod
    def _positions_from_json(positions):
        """
        تحول مواقع JSON إلى tuples.
        """

        converted_positions = []

        for position in positions:
            if (
                not isinstance(position, list)
                or len(position) != 2
            ):
                raise ValueError(
                    "Invalid position in JSON file."
                )

            converted_positions.append(
                (
                    int(position[0]),
                    int(position[1])
                )
            )

        return converted_positions

    def to_dictionary(self):
        """
        تحول الخريطة إلى Dictionary
        جاهز للحفظ داخل JSON.
        """

        return {
            "width": self.width,
            "height": self.height,

            "grid": [
                [
                    cell.name
                    for cell in row
                ]
                for row in self.grid
            ],

            "wall_positions": (
                self._positions_to_json(
                    self.wall_positions
                )
            ),

            "static_obstacles": (
                self._positions_to_json(
                    self.static_obstacles
                )
            ),

            "dynamic_obstacles": (
                self._positions_to_json(
                    self.dynamic_obstacles
                )
            ),

            "charging_station_positions": (
                self._positions_to_json(
                    self.charging_station_positions
                )
            ),

            "loading_station_positions": (
                self._positions_to_json(
                    self.loading_station_positions
                )
            ),

            "delivery_station_positions": (
                self._positions_to_json(
                    self.delivery_station_positions
                )
            )
        }

    def save_map_to_json(
        self,
        filename=None,
        directory="saved_maps"
    ):
        """
        تحفظ الخريطة الحالية داخل ملف JSON.

        إذا لم يتم تمرير اسم ملف،
        يتم إنشاء اسم يحتوي على التاريخ والوقت.
        """

        os.makedirs(
            directory,
            exist_ok=True
        )

        if filename is None:
            timestamp = datetime.now().strftime(
                "%Y-%m-%d_%H-%M-%S"
            )

            filename = (
                f"warehouse_map_{timestamp}.json"
            )

        # إذا تم تمرير اسم فقط، خزنه في saved_maps.
        # وإذا تم تمرير مسار كامل، استخدمه كما هو.
        if os.path.dirname(filename):
            file_path = filename
        else:
            file_path = os.path.join(
                directory,
                filename
            )

        map_data = self.to_dictionary()

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as json_file:
            json.dump(
                map_data,
                json_file,
                indent=4,
                ensure_ascii=False
            )

        print(
            "Map saved successfully:",
            file_path
        )

        return file_path

    @classmethod
    def load_map_from_json(cls, filename):
        """
        تنشئ Environment جديدة من ملف JSON محفوظ.
        """

        if not os.path.exists(filename):
            raise FileNotFoundError(
                f"Map file was not found: {filename}"
            )

        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as json_file:
            map_data = json.load(
                json_file
            )

        required_fields = [
            "width",
            "height",
            "grid"
        ]

        for field in required_fields:
            if field not in map_data:
                raise ValueError(
                    f"Missing field in JSON: {field}"
                )

        width = int(
            map_data["width"]
        )

        height = int(
            map_data["height"]
        )

        grid_data = map_data[
            "grid"
        ]

        if len(grid_data) != height:
            raise ValueError(
                "JSON grid height does not match "
                "the saved height."
            )

        environment = cls(
            width=width,
            height=height
        )

        new_grid = []

        for row in grid_data:
            if len(row) != width:
                raise ValueError(
                    "JSON grid width does not match "
                    "the saved width."
                )

            converted_row = []

            for cell_name in row:
                try:
                    converted_row.append(
                        CellType[cell_name]
                    )

                except KeyError as error:
                    raise ValueError(
                        f"Unknown CellType in JSON: "
                        f"{cell_name}"
                    ) from error

            new_grid.append(
                converted_row
            )

        environment.grid = new_grid

        environment.wall_positions = (
            cls._positions_from_json(
                map_data.get(
                    "wall_positions",
                    []
                )
            )
        )

        environment.static_obstacles = (
            cls._positions_from_json(
                map_data.get(
                    "static_obstacles",
                    []
                )
            )
        )

        environment.dynamic_obstacles = (
            cls._positions_from_json(
                map_data.get(
                    "dynamic_obstacles",
                    []
                )
            )
        )

        environment.charging_station_positions = (
            cls._positions_from_json(
                map_data.get(
                    "charging_station_positions",
                    []
                )
            )
        )

        environment.loading_station_positions = (
            cls._positions_from_json(
                map_data.get(
                    "loading_station_positions",
                    []
                )
            )
        )

        environment.delivery_station_positions = (
            cls._positions_from_json(
                map_data.get(
                    "delivery_station_positions",
                    []
                )
            )
        )

        # دعم أسماء المفاتيح القديمة إن وُجدت
        if not environment.wall_positions:
            environment.wall_positions = (
                cls._positions_from_json(
                    map_data.get(
                        "walls",
                        []
                    )
                )
            )

        if not environment.static_obstacles:
            environment.static_obstacles = (
                cls._positions_from_json(
                    map_data.get(
                        "static_obstacle_positions",
                        map_data.get(
                            "static_obstacles",
                            []
                        )
                    )
                )
            )

        if (
            not
            environment.charging_station_positions
        ):
            environment.charging_station_positions = (
                cls._positions_from_json(
                    map_data.get(
                        "charging_stations",
                        []
                    )
                )
            )

        if (
            not
            environment.loading_station_positions
        ):
            environment.loading_station_positions = (
                cls._positions_from_json(
                    map_data.get(
                        "loading_stations",
                        []
                    )
                )
            )

        if (
            not
            environment.delivery_station_positions
        ):
            environment.delivery_station_positions = (
                cls._positions_from_json(
                    map_data.get(
                        "delivery_stations",
                        []
                    )
                )
            )

        environment.validate_loaded_map()

        print(
            "Map loaded successfully:",
            filename
        )

        return environment

    def validate_loaded_map(self):
        """
        تتحقق من أن الخريطة المحملة من JSON صحيحة.
        """

        if len(self.grid) != self.height:
            raise ValueError(
                "Invalid grid height."
            )

        for row in self.grid:
            if len(row) != self.width:
                raise ValueError(
                    "Invalid grid width."
                )

        for position in (
            self.wall_positions
            + self.static_obstacles
            + self.dynamic_obstacles
            + self.charging_station_positions
            + self.loading_station_positions
            + self.delivery_station_positions
        ):
            x, y = position

            if not self.is_within_bounds(x, y):
                raise ValueError(
                    f"Loaded position {position} "
                    "is outside the map."
                )

        if not self.charging_station_positions:
            raise ValueError(
                "Loaded map has no charging station."
            )

        if not self.loading_station_positions:
            raise ValueError(
                "Loaded map has no loading station."
            )

        if not self.delivery_station_positions:
            raise ValueError(
                "Loaded map has no delivery station."
            )

        return True