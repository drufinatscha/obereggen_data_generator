"""Custom exceptions for data generation"""


class DataGenerationError(Exception):
    """Base exception for all data generation errors"""
    pass


class MissingDependencyError(DataGenerationError):
    """Raised when required dimension CSV file is missing"""

    def __init__(self, table_name: str, dependency: str):
        self.table_name = table_name
        self.dependency = dependency
        super().__init__(
            f"Cannot generate {table_name}: Missing dependency file '{dependency}'. "
            f"Please generate the required dimension table first."
        )


class InvalidDataError(DataGenerationError):
    """Raised when CSV data is invalid or corrupted"""
    pass
