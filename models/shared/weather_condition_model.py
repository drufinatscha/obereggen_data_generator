class WeatherConditionModel:
    _id_counter = 1

    def __init__(self, condition):
        self.weather_condition_id = WeatherConditionModel._id_counter
        WeatherConditionModel._id_counter += 1

        self.condition = condition
