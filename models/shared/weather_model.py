class WeatherModel:
    _id_counter = 1

    def __init__(self, temperature, precipitation, wind_speed, humidity, sunshine):
        self.weather_id = WeatherModel._id_counter
        WeatherModel._id_counter += 1

        self.temperature = temperature
        self.precipitation = precipitation
        self.wind_speed = wind_speed
        self.humidity = humidity
        self.sunshine = sunshine
