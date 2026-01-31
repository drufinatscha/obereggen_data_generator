import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.snow_making.energy_source_model import EnergySourceModel


class DimEnergySource(SchemaComponent):
    def __init__(self):
        name = "dim_energy_source"
        columns = [
            Column("energy_source_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("energy_source_name", "VARCHAR", "NOT NULL"),
            Column("energy_type", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.energy_sources = []

    def generate_data(self) -> str:
        """Generate energy source dimension data."""
        # source_id is auto-generated
        # source_name are energy providers (e.g. "Alperia", "Dolomiti Energia", etc.)
        # energy_type can be "renewable", "non-renewable", etc.
        energy_sources_info = [
            ("Alperia", "renewable"),
            ("Dolomiti Energia", "renewable"),
            ("Edison", "non-renewable"),
            ("Enel", "renewable"),
            ("A2A", "non-renewable"),
        ]
        for source_name, energy_type in energy_sources_info:
            new_source = EnergySourceModel(source_name, energy_type)
            self.energy_sources.append(new_source)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for source_obj in self.energy_sources:
                writer.writerow(source_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.energy_sources)} rows."
