import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.snow_making.water_source_model import WaterSourceModel


class DimWaterSource(SchemaComponent):
    def __init__(self):
        name = "dim_water_source"
        columns = [
            Column("water_source_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("water_source_name", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.water_sources = []

    def generate_data(self) -> str:
        """Generate water source dimension data."""
        # water_source_id is auto-generated
        # water_source_name can be "lake", "river", "reservoir", etc.
        water_source_names = [
            "lake",
            "river",
            "reservoir",
            "well",
            "municipal supply",
        ]
        for source_name in water_source_names:
            new_source = WaterSourceModel(source_name)
            self.water_sources.append(new_source)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for source_obj in self.water_sources:
                writer.writerow(source_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.water_sources)} rows."
