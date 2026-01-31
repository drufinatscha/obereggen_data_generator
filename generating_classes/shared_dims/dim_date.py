import csv
from datetime import date, datetime, timedelta
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.shared.date_model import DateModel


class DimDate(SchemaComponent):
    def __init__(self):
        name = "dim_date"
        columns = [
            Column("date_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            # add a column for the full date for easier joins
            Column("full_datetime", "DATETIME", "NOT NULL"),
            # minute_quarter: 0, 15, 30, 45
            # fact_lift_operations accesses minutes 8:30 to 16:30
            Column("minute_quarter", "DECIMAL", "NOT NULL"),
            # fact_skipass_sales accesses only hours from 8-17
            Column("hour", "INTEGER", "NOT NULL"),
            # early_morning, morning, midday, afternoon, night
            Column("time_slot", "VARCHAR", "NOT NULL"),
            # day is 1-31
            Column("day", "INTEGER", "NOT NULL"),
            # month is 1-12 (just use 11-12, 1-4 for ski season)
            Column("month", "INTEGER", "NOT NULL"),
            # nov dez 2024, jan feb mar apr 2025
            Column("year", "INTEGER", "NOT NULL"),
            Column("is_weekend", "BOOLEAN", "NOT NULL"),
            Column("is_holiday", "BOOLEAN", "NOT NULL"),
            # peakseason, off-season
            # peakseason: 22.12.2024 - 6.1.2025, 15.2.2025 - 22.3.2025
            Column("season_type", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.dates = []

    def generate_data(self) -> str:
        """Generate date dimension data."""
        # Reset counter and prepare file path
        DateModel._id_counter = 1
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        # Define the exact start and end of the ski season
        start_date = date(2024, 11, 1)
        end_date = date(2025, 4, 30)

        # Open file and setup CSV writer
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            batch = []
            batch_size = 5000  # Number of rows to hold in RAM before writing
            current_day = start_date

            print(f"Generating date data from {start_date} to {end_date}...")

            # 3. Calendar-aware Loop (Fixes the ValueError)
            while current_day <= end_date:
                for hour in range(0, 24):
                    for minute in [0, 15, 30, 45]:
                        # CREATE THE OBJECT
                        new_date = DateModel(
                            full_datetime=datetime(
                                year=current_day.year,
                                month=current_day.month,
                                day=current_day.day,
                                hour=hour,
                                minute=minute
                            )
                        )

                        # Add to batch (using __dict__ for direct mapping)
                        batch.append(new_date.__dict__)

                        # Batch writing to save memory
                        if len(batch) >= batch_size:
                            writer.writerows(batch)
                            batch = []

                # Safe step to the next day (handles leap years/month lengths)
                current_day += timedelta(days=1)

            # Write remaining rows
            if batch:
                writer.writerows(batch)

        total_rows = DateModel._id_counter - 1
        return f"CSV file '{csv_filename}' created successfully with {total_rows} rows."
