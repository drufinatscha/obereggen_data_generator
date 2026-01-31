from datetime import datetime
from typing import Optional


class CustomerModel:
    """Model representing a customer with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, segment_id: int, first_name: str, last_name: str,
                 birth_date: datetime, customer_type: str,
                 country_of_origin: Optional[str] = None) -> None:
        """
        Initialize a Customer.

        Args:
            segment_id: Customer segment ID (must be positive)
            first_name: Customer first name (non-empty)
            last_name: Customer last name (non-empty)
            birth_date: Customer birth date
            customer_type: Type of customer ('adult', 'child', 'senior', 'junior', 'young adult')
            country_of_origin: Country code (optional)

        Raises:
            ValueError: If any input validation fails
        """
        # Input validation
        if not isinstance(segment_id, int) or segment_id < 1:
            raise ValueError(
                f"Invalid segment_id: {segment_id}. Must be positive integer.")

        if not first_name or not first_name.strip():
            raise ValueError("First name cannot be empty")

        if not last_name or not last_name.strip():
            raise ValueError("Last name cannot be empty")

        if customer_type not in ['adult', 'child', 'senior', 'junior', 'young adult']:
            raise ValueError(
                f"Invalid customer_type: {customer_type}. Must be one of: adult, child, senior, junior, young adult")

        # Validate age is reasonable
        birth_date_val = birth_date.date() if hasattr(
            birth_date, 'date') else birth_date
        age = (datetime.now().date() - birth_date_val).days // 365
        if not 0 <= age <= 120:
            raise ValueError(
                f"Invalid age calculated: {age} years. Must be between 0 and 120.")

        # Assign values after validation
        self.customer_id: int = CustomerModel._id_counter
        CustomerModel._id_counter += 1

        self.segment_id: int = segment_id
        self.first_name: str = first_name.strip()
        self.last_name: str = last_name.strip()
        self.birth_date: datetime = birth_date_val
        self.customer_type: str = customer_type
        self.country_of_origin: Optional[str] = country_of_origin
