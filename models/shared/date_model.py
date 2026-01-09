import datetime


class DateModel:
    _id_counter = 1

    def __init__(self, year, month, day, hour, minute):
        self.date_id = DateModel._id_counter
        DateModel._id_counter += 1

        self.year = year
        self.month = month
        self.day = day
        self.hour = hour
        self.minute_quarter = minute

        # Logic is encapsulated within the object upon creation
        self.time_slot = self._calculate_time_slot()
        self.is_weekend = self._check_weekend()
        self.is_holiday = self._check_holiday()
        self.season_type = self._calculate_season()

    def _calculate_time_slot(self):
        if self.hour >= 18 or self.hour < 8:
            return "night"
        if self.hour < 10:
            return "early_morning"
        if self.hour < 12:
            return "morning"
        if self.hour < 14:
            return "midday"
        return "afternoon"

    def _check_weekend(self):
        return datetime.date(self.year, self.month, self.day).weekday() >= 5

    def _check_holiday(self):
        holidays = [(8, 12), (25, 12), (26, 12), (1, 1),
                    (6, 1), (20, 4), (21, 4), (25, 4)]
        return (self.day, self.month) in holidays

    def _calculate_season(self):
        # Your specific peak season logic
        is_peak = ((self.month == 12 and self.day >= 22) or
                   (self.month == 1 and self.day <= 6) or
                   (self.month == 2 and self.day >= 15) or
                   (self.month == 3 and self.day <= 22))
        return "peakseason" if is_peak else "off-season"
