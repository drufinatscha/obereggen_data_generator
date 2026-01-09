class SnowMachineModel:
    _id_counter = 1

    def __init__(self, slope_id, manufacturer, installation_year, model,
                 max_water_consumption_liters_per_hour, max_energy_consumption_kwh_per_hour,
                 max_snow_production_m3_per_hour):
        self.machine_id = SnowMachineModel._id_counter
        SnowMachineModel._id_counter += 1

        self.slope_id = slope_id
        self.manufacturer = manufacturer
        self.installation_year = installation_year
        self.model = model
        self.max_water_consumption_liters_per_hour = max_water_consumption_liters_per_hour
        self.max_energy_consumption_kwh_per_hour = max_energy_consumption_kwh_per_hour
        self.max_snow_production_m3_per_hour = max_snow_production_m3_per_hour
