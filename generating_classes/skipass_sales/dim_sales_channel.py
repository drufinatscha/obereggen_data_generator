import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.skipass_sales.sales_channel_model import SalesChannelModel


class DimSalesChannel(SchemaComponent):
    def __init__(self):
        name = "dim_sales_channel"
        columns = [
            Column("sales_channel_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            # E.g., "online", "cash-desk", "third-party vendor", etc.
            Column("channel_name", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.sales_channels = []

    def generate_data(self) -> str:
        """Generate sales channel dimension data."""
        channel_names = [
            "online",
            "cash-desk",
            "third-party vendor",
        ]
        for channel_name in channel_names:
            new_channel = SalesChannelModel(channel_name)
            self.sales_channels.append(new_channel)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for channel_obj in self.sales_channels:
                writer.writerow(channel_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.sales_channels)} rows."
