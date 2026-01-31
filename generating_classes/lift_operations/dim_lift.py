import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.lift_operations.lift_model import LiftModel


class DimLift(SchemaComponent):
    def __init__(self):
        name = "dim_lift"
        columns = [
            Column("lift_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("lift_name", "VARCHAR", "NOT NULL"),
            Column("lift_type", "VARCHAR", "NOT NULL"),
            Column("ski_area", "VARCHAR", "NOT NULL"),
            Column("capacity_per_hour", "INTEGER", "NOT NULL"),
            Column("duration_minutes", "INTEGER", "NOT NULL"),
            Column("cost_per_ride", "FLOAT", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.lifts = []

    def generate_data(self) -> str:
        """Generate lift dimension data."""
        # Clear previous data and reset counter
        self.lifts = []
        LiftModel._id_counter = 1

        lifts_data = [
            ("Obereggen-Oberholz", "Chairlift (Detachable)",
             "Obereggen", 2400, 6, 13.50),
            ("Absam Maierl", "Chairlift (Detachable)", "Obereggen", 2800, 5, 11.00),
            ("Ochsenweide", "Gondola", "Obereggen", 2000, 5, 11.00),
            ("Reiterjoch", "Chairlift (Detachable)", "Obereggen", 2400, 2, 8.00),
            ("Eben", "Drag Lift", "Obereggen", 720, 5, 5.00),
            ("Obereggen", "Chairlift", "Obereggen", 2000, 3, 7.00),
            ("Laner", "Telemix (Chair/Gondola)", "Obereggen", 2300, 2, 8.00),
            ("Monte Agnello", "Chairlift (Detachable)", "Pampeago", 2400, 5, 11.00),
            ("Tresca", "Chairlift (Detachable)", "Pampeago", 1800, 6, 10.00),
            ("Latemar", "Chairlift", "Pampeago", 2200, 4, 9.00),
            ("Plateau", "Chairlift", "Pampeago", 1800, 4, 8.00),
            ("Campo Scuola Latemar", "Chairlift", "Pampeago", 1800, 4, 5.00),
            ("Pala Santa", "Chairlift (Detachable)", "Pampeago", 2000, 5, 11.00),
            ("Campanil", "Chairlift (Detachable)", "Pampeago", 2650, 2, 8.00),
            ("Residenza-Passo Feudo", "Chairlift", "Pampeago", 2000, 6, 11.00),
            ("Stalimen-Gardoné", "Gondola", "Predazzo", 2200, 13, 16.00),
            ("Gardoné-Passo Feudo", "Chairlift", "Predazzo", 2000, 7, 12.00),
            ("Campo Scuola Gardoné", "Chairlift", "Predazzo", 1800, 4, 5.00),
        ]

        # Create model objects
        for lift_data in lifts_data:
            lift_obj = LiftModel(lift_data[0], lift_data[1], lift_data[2],
                                 lift_data[3], lift_data[4], lift_data[5])
            self.lifts.append(lift_obj)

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
            for lift_obj in self.lifts:
                writer.writerow(lift_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.lifts)} rows."
