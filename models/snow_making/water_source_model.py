class WaterSourceModel:
    """Model representing a water source with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, water_source_name: str) -> None:
        """
        Initialize a WaterSource.

        Args:
            water_source_name: Name of the water source
        """
        if not water_source_name or not water_source_name.strip():
            raise ValueError("Water source name cannot be empty")

        self.water_source_id: int = WaterSourceModel._id_counter
        WaterSourceModel._id_counter += 1

        self.water_source_name: str = water_source_name.strip()
