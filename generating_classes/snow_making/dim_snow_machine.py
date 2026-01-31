import csv
from datetime import datetime, timedelta
import os
import random
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.snow_making.snow_machine_model import SnowMachineModel


class DimSnowMachine(SchemaComponent):
    def __init__(self):
        name = "dim_snow_machine"
        columns = [
            Column("machine_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("slope_id", "INTEGER",
                   "NOT NULL REFERENCES dim_slope(slope_id)"),
            Column("manufacturer", "VARCHAR", "NOT NULL"),
            Column("installation_year", "INTEGER", "NOT NULL"),
            Column("model", "VARCHAR", "NOT NULL"),
            Column("max_water_consumption_liters_per_hour",
                   "DECIMAL", "NOT NULL"),
            Column("max_energy_consumption_kwh_per_hour",
                   "DECIMAL", "NOT NULL"),
            Column("max_snow_production_m3_per_hour", "DECIMAL", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.snow_machines = []

    def generate_data(self) -> str:
        """
        Generates realistic snow machine data for Obereggen.
        Focuses on local manufacturers (TechnoAlpin, Sufag).
        """
        SnowMachineModel._id_counter = 1
        self.snow_machines = []

        # Define real-world South Tyrolean / Alpine models and their specs
        # Manufacturer: { Model: (Water_L/h, Energy_kWh/h, Snow_m3/h) }
        machine_specs = {
            "TechnoAlpin": {
                "TR10": (36000, 22.0, 105.0),  # Top-tier fan gun
                "TF10": (34000, 19.5, 90.0),   # Standard fan gun
                "V3": (7200, 4.0, 25.0),       # Snow lance (lower energy)
            },
            "Sufag": {
                "Compact Peak": (32000, 18.0, 85.0),
                "Super Power": (35000, 21.0, 100.0),
            },
            "DemacLenko": {
                "Titan 2.0": (38000, 23.0, 110.0),
            }
        }

        manufacturers = list(machine_specs.keys())
        # Heavy weighting toward TechnoAlpin (local Bolzano company)
        manuf_weights = [75, 15, 10]

        # Logic: Assign machines to slopes
        # We assume about 3-8 machines per slope depending on length
        for slope_id in range(1, 42):
            num_machines_on_slope = random.randint(3, 8)

            for _ in range(num_machines_on_slope):
                manufacturer = random.choices(
                    manufacturers, weights=manuf_weights, k=1)[0]
                model = random.choice(list(machine_specs[manufacturer].keys()))
                specs = machine_specs[manufacturer][model]

                # Installation year between 2010 and 2024
                install_year = datetime.now().year - random.randint(0, 14)

                # Add a small random variance (+/- 5%) to specs to avoid duplicate rows
                variance = random.uniform(0.95, 1.05)

                machine_obj = SnowMachineModel(
                    slope_id=slope_id,
                    manufacturer=manufacturer,
                    installation_year=install_year,
                    model=model,
                    max_water_consumption_liters_per_hour=round(
                        specs[0] * variance, 2),
                    max_energy_consumption_kwh_per_hour=round(
                        specs[1] * variance, 2),
                    max_snow_production_m3_per_hour=round(
                        specs[2] * variance, 2)
                )
                self.snow_machines.append(machine_obj)

        # Write to CSV
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for machine in self.snow_machines:
                writer.writerow(machine.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.snow_machines)} rows."
