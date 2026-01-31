from typing import Optional


class CashDeskModel:
    """Model representing a cash desk with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, cash_desk_name: str, ski_area: Optional[str] = None) -> None:
        """
        Initialize a CashDesk.

        Args:
            cash_desk_name: Name of the cash desk
            ski_area: Ski area name (optional)
        """
        if not cash_desk_name or not cash_desk_name.strip():
            raise ValueError("Cash desk name cannot be empty")

        self.cash_desk_id: int = CashDeskModel._id_counter
        CashDeskModel._id_counter += 1

        self.cash_desk_name: str = cash_desk_name.strip()
        self.ski_area: Optional[str] = ski_area
