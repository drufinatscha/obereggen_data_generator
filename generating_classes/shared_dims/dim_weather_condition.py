import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.shared.weather_condition_model import WeatherConditionModel


class DimWeatherCondition(SchemaComponent):
    def __init__(self, conditions=None):
        name = "dim_weather_condition"
        self.conditions = conditions or [
            "perfect", "good", "fair", "poor", "stormy", "unsafe"]

        columns = [
            Column("weather_condition_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("condition", "VARCHAR", "NOT NULL")
        ]
        super().__init__(name, columns)
        self.weather_conditions = []

    def generate_data(self):
        """Demonstrates Polymorphism: implementing the abstract method."""
        # Clear previous data and reset counter
        self.weather_conditions = []
        WeatherConditionModel._id_counter = 1

        # Create model objects
        for value in self.conditions:
            condition_obj = WeatherConditionModel(value)
            self.weather_conditions.append(condition_obj)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            # Get column names from the columns definition
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            # Write header
            writer.writeheader()

            # Write data rows
            for condition_obj in self.weather_conditions:
                writer.writerow(condition_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.weather_conditions)} rows."
