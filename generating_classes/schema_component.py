from abc import ABC, abstractmethod
from typing import List, Dict, Any


class SchemaComponent(ABC):
    """
    Abstract base class for all dimension and fact tables.

    This class enforces a contract that all subclasses must implement
    the generate_data method, demonstrating OOP inheritance and polymorphism.
    """

    def __init__(self, name: str, arguments: List) -> None:
        """
        Initialize a schema component.

        Args:
            name: Table name
            arguments: List of Column objects defining the table structure
        """
        self.name: str = name
        self.table_name: str = name  # Alias for consistency
        self.arguments: List = arguments
        self.columns: List = arguments  # Alias for consistency

    def create_table_sql(self) -> str:
        """
        Generate SQL CREATE TABLE statement.

        This method works for every subclass, demonstrating code reuse
        through inheritance.

        Returns:
            SQL CREATE TABLE statement as a string
        """
        columns = []
        for arg in self.arguments:
            if hasattr(arg, '__str__'):  # Column object
                columns.append(str(arg))
            else:  # dict format (for backward compatibility)
                column_def = f"{arg['name']} {arg['type']}"
                if 'constraints' in arg:
                    column_def += f" {arg['constraints']}"
                columns.append(column_def)
        columns_str = ", \n    ".join(columns)
        return f"CREATE TABLE {self.name} (\n    {columns_str}\n);"

    def _build_insert_from_dict(self, data_dict: Dict[str, Any]) -> str:
        """
        Build SQL INSERT statement from a dictionary.

        This demonstrates 'Defensive Programming' in OOP by safely
        handling different data types and missing values.

        Args:
            data_dict: Dictionary mapping column names to values

        Returns:
            SQL INSERT statement as a string
        """
        col_names = [col.name for col in self.columns]
        values = []

        for col in self.columns:
            val = data_dict.get(col.name)

            # Formatting logic based on data type
            if isinstance(val, str):
                values.append(f"'{val}'")
            elif isinstance(val, bool):
                values.append("TRUE" if val else "FALSE")
            else:
                values.append(str(val))

        return f"INSERT INTO {self.table_name} ({', '.join(col_names)}) VALUES ({', '.join(values)});"

    @abstractmethod
    def generate_data(self) -> str:
        """
        Generate data for this table and write to CSV.

        This is an abstract method that MUST be implemented by all subclasses.
        Each subclass implements its own data generation logic.

        Returns:
            Success message with record count

        Raises:
            NotImplementedError: If subclass doesn't implement this method
        """
        pass
