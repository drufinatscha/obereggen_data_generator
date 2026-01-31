class CustomerSegmentModel:
    """Model representing a customer segment with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, pass_category: str, age_group: str) -> None:
        """
        Initialize a CustomerSegment.

        Args:
            pass_category: Category of pass
            age_group: Age group classification
        """
        self.segment_id: int = CustomerSegmentModel._id_counter
        CustomerSegmentModel._id_counter += 1

        self.pass_category: str = pass_category
        self.age_group: str = age_group
