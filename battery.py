class Battery:
    def __init__(
        self,
        max_level=40,
        movement_cost=1,
        charging_rate=2,
        safety_margin=4
    ):
        # أقصى سعة للبطارية
        self.max_level = max(1, max_level)

        # مستوى البطارية الحالي
        self.level = self.max_level

        # مقدار الاستهلاك لكل حركة
        self.movement_cost = max(1, movement_cost)

        # مقدار الشحن بكل خطوة
        self.charging_rate = max(1, charging_rate)

        # هامش الأمان قبل التوجه للشحن
        self.safety_margin = max(0, safety_margin)

    def consume(self):
        """
        تنقص البطارية بعد كل حركة.
        """

        self.level -= self.movement_cost

        if self.level < 0:
            self.level = 0

    def charge(self):
        """
        تشحن البطارية.
        """

        self.level += self.charging_rate

        if self.level > self.max_level:
            self.level = self.max_level

    def is_empty(self):
        """
        هل البطارية فارغة؟
        """

        return self.level == 0

    def is_full(self):
        """
        هل البطارية ممتلئة؟
        """

        return self.level == self.max_level

    def is_low(self):
        """
        هل البطارية منخفضة؟
        """

        return self.level <= self.safety_margin

    def needs_charging(
        self,
        distance_to_charger
    ):
        """
        هل البطارية تكفي للوصول
        إلى أقرب محطة شحن؟
        """

        required_energy = (
            distance_to_charger
            + self.safety_margin
        )

        return self.level <= required_energy

    def get_percentage(self):
        """
        ترجع نسبة البطارية.
        """

        return (
            self.level
            / self.max_level
        ) * 100

    def reset(self):
        """
        إعادة تعبئة البطارية بالكامل.
        """

        self.level = self.max_level