class FactSnowMakingModel:
    _id_counter = 1

    def __init__(self, date_id, slope_id, snow_making_duration, water_used, energy_consumed):
        self.snow_making_id = FactSnowMakingModel._id_counter
        FactSnowMakingModel._id_counter += 1

        self.date_id = date_id
        self.slope_id = slope_id
        self.snow_making_duration = snow_making_duration
        self.water_used = water_used
        self.energy_consumed = energy_consumed
