class FactLiftOperationsModel:
    """Model representing a lift operation record with auto-incrementing ID."""

    _lift_operation_id_counter: int = 1

    def __init__(self, date_id: int, lift_id: int, weather_id: int, slope_id: int,
                 segment_id: int, total_duration_minutes: int, utilization_percentage: int) -> None:
        """
        Initialize a FactLiftOperations record.

        Args:
            date_id: Foreign key to dim_date
            lift_id: Foreign key to dim_lift
            weather_id: Foreign key to dim_weather
            slope_id: Foreign key to dim_slope
            segment_id: Foreign key to dim_customer_segment
            total_duration_minutes: Total duration in minutes
            utilization_percentage: Utilization percentage (0-100)
        """
        self.lift_operation_id: int = FactLiftOperationsModel._lift_operation_id_counter
        FactLiftOperationsModel._lift_operation_id_counter += 1

        self.date_id: int = date_id
        self.lift_id: int = lift_id
        self.weather_id: int = weather_id
        self.slope_id: int = slope_id
        self.segment_id: int = segment_id
        self.total_duration_minutes: int = total_duration_minutes
        self.utilization_percentage: int = utilization_percentage
