from enum import Enum


class CellType(Enum):
    EMPTY = 0
    WALL = 1
    SHELF = 2
    CHARGING_STATION = 3
    LOADING_STATION = 4
    DELIVERY_STATION = 5


class Direction(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


class RobotState(Enum):
    IDLE = 0
    MOVING = 1
    LOADING = 2
    DELIVERING = 3
    CHARGING = 4
    WAITING = 5
    STUCK = 6