class FactSnowMakingModel:
    """Model representing a snow making operation record with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, date_id: int, slope_id: int, snow_making_duration: int,
                 water_used: float, energy_consumed: float) -> None:
        """
        Initialize a FactSnowMaking record.

        Args:
            date_id: Foreign key to dim_date
            slope_id: Foreign key to dim_slope
            snow_making_duration: Duration in minutes
            water_used: Water used in liters
            energy_consumed: Energy consumed in kWh
        """
        self.snow_making_id: int = FactSnowMakingModel._id_counter
        FactSnowMakingModel._id_counter += 1

        self.date_id: int = date_id
        self.slope_id: int = slope_id
        self.snow_making_duration: int = snow_making_duration
        self.water_used: float = water_used
        self.energy_consumed: float = energy_consumed
