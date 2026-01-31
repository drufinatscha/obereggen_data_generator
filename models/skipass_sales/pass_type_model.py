class PassTypeModel:
    """Model representing a ski pass type with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, pass_name: str, duration_days: int, category: str) -> None:
        """
        Initialize a PassType.

        Args:
            pass_name: Name of the pass
            duration_days: Duration in days
            category: Category of the pass

        Raises:
            ValueError: If any input validation fails
        """
        if not pass_name or not pass_name.strip():
            raise ValueError("Pass name cannot be empty")

        if duration_days < 0:
            raise ValueError(
                f"Invalid duration_days: {duration_days}. Must be non-negative.")

        self.skipass_type_id: int = PassTypeModel._id_counter
        PassTypeModel._id_counter += 1

        self.pass_name: str = pass_name.strip()
        self.duration_days: int = duration_days
        self.category: str = category
