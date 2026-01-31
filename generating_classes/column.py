class Column:
    """Represents a database column with name, data type, and constraints."""

    def __init__(self, name: str, data_type: str, constraints: str = "") -> None:
        """
        Initialize a Column.

        Args:
            name: Column name
            data_type: SQL data type (e.g., 'INTEGER', 'VARCHAR', 'DECIMAL')
            constraints: SQL constraints (e.g., 'PRIMARY KEY', 'NOT NULL')
        """
        self.name: str = name
        self.data_type: str = data_type
        self.constraints: str = constraints

    def __str__(self) -> str:
        """Return SQL column definition."""
        return f"{self.name} {self.data_type} {self.constraints}".strip()
