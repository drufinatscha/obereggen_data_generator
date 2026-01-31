from typing import Optional


class LiftModel:
    """Model representing a ski lift with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, lift_name: str, lift_type: str, ski_area: str,
                 capacity_per_hour: int, duration_minutes: int, cost_per_ride: float) -> None:
        """
        Initialize a Lift.

        Args:
            lift_name: Name of the lift
            lift_type: Type (e.g., 'chairlift', 'gondola', 'cable car')
            ski_area: Ski area name
            capacity_per_hour: Number of people per hour
            duration_minutes: Duration of ride in minutes
            cost_per_ride: Cost per ride in euros

        Raises:
            ValueError: If any input validation fails
        """
        if not lift_name or not lift_name.strip():
            raise ValueError("Lift name cannot be empty")

        if capacity_per_hour < 0:
            raise ValueError(
                f"Invalid capacity_per_hour: {capacity_per_hour}. Must be non-negative.")

        if duration_minutes <= 0:
            raise ValueError(
                f"Invalid duration_minutes: {duration_minutes}. Must be positive.")

        if cost_per_ride < 0:
            raise ValueError(
                f"Invalid cost_per_ride: {cost_per_ride}. Must be non-negative.")

        self.lift_id: int = LiftModel._id_counter
        LiftModel._id_counter += 1

        self.lift_name: str = lift_name.strip()
        self.lift_type: str = lift_type
        self.ski_area: str = ski_area
        self.capacity_per_hour: int = capacity_per_hour
        self.duration_minutes: int = duration_minutes
        self.cost_per_ride: float = cost_per_ride
