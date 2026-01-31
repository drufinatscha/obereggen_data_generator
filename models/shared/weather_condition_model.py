class WeatherConditionModel:
    """Model representing a weather condition category with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, condition: str) -> None:
        """
        Initialize a WeatherCondition.

        Args:
            condition: Weather condition description
        """
        if not condition or not condition.strip():
            raise ValueError("Condition cannot be empty")

        self.weather_condition_id: int = WeatherConditionModel._id_counter
        WeatherConditionModel._id_counter += 1

        self.condition: str = condition.strip()
