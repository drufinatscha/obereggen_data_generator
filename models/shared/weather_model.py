class WeatherModel:
    """Model representing weather data with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, temperature: str, precipitation: str, wind_speed: str,
                 humidity: str, sunshine: str) -> None:
        """
        Initialize a Weather record using descriptive labels.
        """
        # Since these are now strings, we remove the numerical '0 <= humidity <= 100' checks.
        # You can add a check to ensure they are actually strings if you want:
        if not all(isinstance(i, str) for i in [temperature, precipitation, wind_speed, humidity, sunshine]):
            raise ValueError(
                "All weather metrics must be descriptive strings.")

        self.weather_id: int = WeatherModel._id_counter
        WeatherModel._id_counter += 1

        self.temperature: str = temperature
        self.precipitation: str = precipitation
        self.wind_speed: str = wind_speed
        self.humidity: str = humidity
        self.sunshine: str = sunshine
