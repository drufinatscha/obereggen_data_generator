import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.lift_operations.customer_segment_model import CustomerSegmentModel


class DimCustomerSegment(SchemaComponent):
    def __init__(self):
        name = "dim_customer_segment"
        columns = [
            Column("segment_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("pass_category", "VARCHAR", "NOT NULL"),
            Column("age_group", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.customer_segments = []

    def generate_data(self) -> str:
        """ 
        segment_id: integer from 1 to N
        pass_category: 1 to 26 from dim_pass_type
        age_group: please give appropriate names for each category: child (4-12), junior(13-17), young adult(18-39), adult(40-64), senior(65+)
        """
        # Clear previous data and reset counter
        self.customer_segments = []
        CustomerSegmentModel._id_counter = 1

        age_groups = ("child", "junior", "young adult", "adult", "senior")

        # Create model objects
        for pass_category in range(1, 27):  # pass_category from 1 to 26
            for age_group in age_groups:
                segment_obj = CustomerSegmentModel(pass_category, age_group)
                self.customer_segments.append(segment_obj)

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
            for segment_obj in self.customer_segments:
                writer.writerow(segment_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.customer_segments)} rows."
