class EnergySourceModel:
    """Model representing an energy source with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, energy_source_name: str, energy_type: str) -> None:
        """
        Initialize an EnergySource.

        Args:
            energy_source_name: Name of the energy source
            energy_type: Type of energy
        """
        if not energy_source_name or not energy_source_name.strip():
            raise ValueError("Energy source name cannot be empty")

        self.energy_source_id: int = EnergySourceModel._id_counter
        EnergySourceModel._id_counter += 1

        self.energy_source_name: str = energy_source_name.strip()
        self.energy_type: str = energy_type
