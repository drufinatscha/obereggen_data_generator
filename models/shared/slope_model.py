class SlopeModel:
    """Model representing a ski slope with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, slope_name: str, difficulty_level: str, length: str, ski_area: str) -> None:
        """
        Initialize a Slope.

        Args:
            slope_name: Name of the slope
            difficulty_level: Difficulty ('blue', 'red', 'black', 'freeride')
            length: Length category ('short', 'medium', 'long', 'very long')
            ski_area: Ski area name

        Raises:
            ValueError: If any input validation fails
        """
        if not slope_name or not slope_name.strip():
            raise ValueError("Slope name cannot be empty")

        valid_difficulties = ['blue', 'red', 'black', 'freeride']
        if difficulty_level not in valid_difficulties:
            raise ValueError(
                f"Invalid difficulty_level: {difficulty_level}. Must be one of: {', '.join(valid_difficulties)}")

        length_values = ['short', 'medium', 'long', 'very long']
        if length not in length_values:
            raise ValueError(
                f"Invalid length: {length}. Must be one of: {', '.join(length_values)}")

        self.slope_id: int = SlopeModel._id_counter
        SlopeModel._id_counter += 1

        self.slope_name: str = slope_name.strip()
        self.difficulty_level: str = difficulty_level
        self.length: str = length
        self.ski_area: str = ski_area
