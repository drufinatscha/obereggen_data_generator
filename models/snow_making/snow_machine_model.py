class SnowMachineModel:
    """Model representing a snow machine with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, slope_id: int, manufacturer: str, installation_year: int, model: str,
                 max_water_consumption_liters_per_hour: float, max_energy_consumption_kwh_per_hour: float,
                 max_snow_production_m3_per_hour: float) -> None:
        """
        Initialize a SnowMachine.

        Args:
            slope_id: Foreign key to dim_slope
            manufacturer: Manufacturer name
            installation_year: Year of installation
            model: Machine model
            max_water_consumption_liters_per_hour: Max water consumption
            max_energy_consumption_kwh_per_hour: Max energy consumption
            max_snow_production_m3_per_hour: Max snow production

        Raises:
            ValueError: If any input validation fails
        """
        if installation_year < 1900 or installation_year > 2100:
            raise ValueError(f"Invalid installation_year: {installation_year}")

        if max_water_consumption_liters_per_hour < 0:
            raise ValueError(
                f"Invalid max_water_consumption: {max_water_consumption_liters_per_hour}")

        if max_energy_consumption_kwh_per_hour < 0:
            raise ValueError(
                f"Invalid max_energy_consumption: {max_energy_consumption_kwh_per_hour}")

        if max_snow_production_m3_per_hour < 0:
            raise ValueError(
                f"Invalid max_snow_production: {max_snow_production_m3_per_hour}")

        self.machine_id: int = SnowMachineModel._id_counter
        SnowMachineModel._id_counter += 1

        self.slope_id: int = slope_id
        self.manufacturer: str = manufacturer
        self.installation_year: int = installation_year
        self.model: str = model
        self.max_water_consumption_liters_per_hour: float = max_water_consumption_liters_per_hour
        self.max_energy_consumption_kwh_per_hour: float = max_energy_consumption_kwh_per_hour
        self.max_snow_production_m3_per_hour: float = max_snow_production_m3_per_hour
