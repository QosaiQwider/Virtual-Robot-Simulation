class Package:
    def __init__(
        self,
        package_id,
        pickup_location,
        destination,
        priority
    ):
        # رقم الطرد
        self.package_id = package_id

        # مكان استلام الطرد
        self.pickup_location = pickup_location

        # مكان التسليم
        self.destination = destination

        # الأولوية (1 = منخفضة، 3 = عالية)
        if priority < 1:
            priority = 1
        elif priority > 3:
            priority = 3

        self.priority = priority

        # WAITING
        # ASSIGNED
        # PICKED_UP
        # DELIVERED
        self.status = "WAITING"

        # الروبوت المسؤول عن الطرد
        self.assigned_robot = None

    # =====================================
    # Status Changes
    # =====================================

    def assign_to_robot(
        self,
        robot_id
    ):
        self.assigned_robot = robot_id
        self.status = "ASSIGNED"

    def pick_up(self):
        self.status = "PICKED_UP"

    def deliver(self):
        self.status = "DELIVERED"

    def release(
        self,
        new_pickup_location=None
    ):
        """
        يستخدم عندما يترك الروبوت الطرد
        بسبب انخفاض البطارية.
        """

        if new_pickup_location is not None:
            self.pickup_location = (
                new_pickup_location
            )

        self.assigned_robot = None
        self.status = "WAITING"

    # =====================================
    # Status Checks
    # =====================================

    def is_waiting(self):
        return self.status == "WAITING"

    def is_assigned(self):
        return self.status == "ASSIGNED"

    def is_picked_up(self):
        return self.status == "PICKED_UP"

    def is_delivered(self):
        return self.status == "DELIVERED"

    # =====================================
    # Utilities
    # =====================================

    def __str__(self):
        return (
            f"{self.package_id} | "
            f"Status: {self.status} | "
            f"Priority: {self.priority}"
        )