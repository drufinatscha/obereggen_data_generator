import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.skipass_sales.pass_type_model import PassTypeModel

# how do we handle customers that buy multiple passes (different types) at once?


class DimSkipassType(SchemaComponent):
    def __init__(self):
        name = "dim_skipass_type"
        columns = [
            Column("skipass_type_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            # E.g., "1-day pass", "2-day pass", "season pass", etc.
            Column("pass_name", "VARCHAR", "NOT NULL"),
            # E.g., 1 for one-day pass, 2 for two-day pass, ...,
            Column("duration_days", "INTEGER", "NOT NULL"),
            # E.g., "adult", "child", "senior", "student", "local" (check at obereggen website)
            Column("category", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.pass_types = []

    def generate_data(self) -> str:
        """
            skipass_type_id: integer from 1 to N
            pass_name:                 
                '1-Day Pass', '2-Day Pass', '3-Day Pass', '4-Day Pass',
                '5-Day Pass', '6-Day Pass', '7-Day Pass', '8-Day Pass',
                '9-Day Pass', '10-Day Pass', '11-Day Pass', '12-Day Pass', ... '21-Day Pass',
                'Half-Day Pass', 'Local Day Pass',
                'Night Skiing Pass', 'Toboggan Pass',
                'Seasonal Pass'
            duration_days: 0 for half-day, 1 for one-day, 2-12 for multi-day, 180 for seasonal
            category: E.g., "adult", "child", "senior", "junior"
        """
        # Clear previous data and reset counter
        self.pass_types = []
        PassTypeModel._id_counter = 1

        pass_types_data = [
            ("Day Pass", 1, "adult")
        ] + [
            (f"{i}-Day Pass", i, "adult") for i in range(2, 22)
        ] + [
            ("Half-Day Pass", 0.5, "adult"),
            ("Local Day Pass", 1, "local"),
            ("Night Skiing Pass", 0.25, "adult"),
            ("Toboggan Pass", 0.25, "adult"),
            ("Seasonal Pass", 180, "adult"),
        ]

        # Create model objects
        for pass_data in pass_types_data:
            pass_obj = PassTypeModel(pass_data[0], pass_data[1], pass_data[2])
            self.pass_types.append(pass_obj)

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
            for pass_obj in self.pass_types:
                writer.writerow(pass_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.pass_types)} rows."
