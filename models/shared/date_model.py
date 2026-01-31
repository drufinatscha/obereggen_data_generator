from datetime import datetime


class DateModel:
    """Model representing a date/time with auto-incrementing ID and calculated attributes."""

    _id_counter: int = 1

    def __init__(self, full_datetime: datetime) -> None:
        """
        Initialize a DateModel.

        Args:
            full_datetime: Datetime object representing the date and time

        Raises:
            ValueError: If datetime is invalid
        """
        if not isinstance(full_datetime, datetime):
            raise ValueError(
                f"Expected datetime object, got {type(full_datetime)}")

        self.date_id: int = DateModel._id_counter
        DateModel._id_counter += 1

        self.full_datetime: datetime = full_datetime
        self.year: int = full_datetime.year
        self.month: int = full_datetime.month
        self.day: int = full_datetime.day
        self.hour: int = full_datetime.hour
        self.minute_quarter: int = full_datetime.minute

        # Logic is encapsulated within the object upon creation
        self.time_slot: str = self._calculate_time_slot()
        self.is_weekend: bool = self._check_weekend()
        self.is_holiday: bool = self._check_holiday()
        self.season_type: str = self._calculate_season()

    def _calculate_time_slot(self) -> str:
        """Calculate time slot based on hour."""
        if self.hour >= 18 or self.hour < 8:
            return "night"
        if self.hour < 10:
            return "early_morning"
        if self.hour < 12:
            return "morning"
        if self.hour < 14:
            return "midday"
        return "afternoon"

    def _check_weekend(self) -> bool:
        """Check if date falls on weekend."""
        return self.full_datetime.weekday() >= 5

    def _check_holiday(self) -> bool:
        """Check if date is a holiday."""
        holidays = [(8, 12), (25, 12), (26, 12), (1, 1),
                    (6, 1), (20, 4), (21, 4), (25, 4)]
        return (self.day, self.month) in holidays

    def _calculate_season(self) -> str:
        """Calculate season type (peak or off-season)."""
        is_peak = ((self.month == 12 and self.day >= 22) or
                   (self.month == 1 and self.day <= 6) or
                   (self.month == 2 and self.day >= 15) or
                   (self.month == 3 and self.day <= 22))
        return "peakseason" if is_peak else "off-season"
