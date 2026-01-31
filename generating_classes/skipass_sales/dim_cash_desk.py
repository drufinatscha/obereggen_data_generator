from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.skipass_sales.cash_desk_model import CashDeskModel
import csv
import os


class DimCashDesk(SchemaComponent):
    def __init__(self):
        name = "dim_cash_desk"
        columns = [
            Column("cash_desk_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("cash_desk_name", "VARCHAR", "NOT NULL"),
            Column("ski_area", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.cash_desks = []

    def generate_data(self) -> str:
        """Generate cash desk dimension data."""
        # make ids 1-N handled by CashDeskModel
        # obereggen has 6 cash desks, pampeago 4, predazzo 5 with names "Cash Desk 1", "Cash Desk 2", ...
        # ski areas: "obereggen", "pampeago", "predazzo"

        ski_areas = {
            "obereggen": 6,
            "pampeago": 4,
            "predazzo": 5
        }
        for ski_area, num_desks in ski_areas.items():
            for i in range(1, num_desks + 1):
                cash_desk_name = f"Cash Desk {i}"
                new_cash_desk = CashDeskModel(cash_desk_name, ski_area)
                self.cash_desks.append(new_cash_desk)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for cash_desk_obj in self.cash_desks:
                writer.writerow(cash_desk_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.cash_desks)} rows."
