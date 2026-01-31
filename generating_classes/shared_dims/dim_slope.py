import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.shared.slope_model import SlopeModel


class DimSlope(SchemaComponent):
    def __init__(self):
        name = "dim_slope"
        columns = [
            Column("slope_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("slope_name", "VARCHAR", "NOT NULL"),
            Column("difficulty_level", "VARCHAR", "NOT NULL"),
            Column("length", "VARCHAR", "NOT NULL"),
            Column("ski_area", "VARCHAR", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.slopes = []

    def generate_data(self) -> str:
        """
        the values should be:
        slope_id: integer from 1 to N
        slope_name: name of the slope
        difficulty_level: "blue", "red", "black"
        length: short (< 750), medium (750-1499), long (1500 - 2499), very long (2500+)
        ski_area: obereggen, pampeago, predazzo
        generate all slopes from the obereggen/latemar ski area
        """
        # Clear previous data and reset counter
        self.slopes = []
        SlopeModel._id_counter = 1

        slopes_data = [
            ("Campo Scuola Eben", "blue", "medium", "Obereggen"),
            ("Oberholz", "red", "very long", "Obereggen"),
            ("Obereggen", "red", "long", "Obereggen"),
            ("Variante Oberholz", "red", "short", "Obereggen"),
            ("Ochsenweide", "red", "long", "Obereggen"),
            ("Laner", "blue", "medium", "Obereggen"),
            ("Maierl", "black", "long", "Obereggen"),
            ("Absam", "red", "very long", "Obereggen"),
            ("Variante Absam", "red", "short", "Obereggen"),
            ("Skiweg Reiterjoch", "blue", "medium", "Obereggen"),
            ("Collegamento Reiteralpe", "blue", "medium", "Obereggen"),
            ("Zanggen", "red", "medium", "Pampeago"),
            ("Zanggen 2", "red", "short", "Pampeago"),
            ("Toler", "blue", "medium", "Pampeago"),
            ("Pala di Santa", "red", "long", "Pampeago"),
            ("Variante Muro Pala Santa", "black", "short", "Pampeago"),
            ("Collegamento Zanggen", "red", "short", "Pampeago"),
            ("Variante Bosco", "red", "medium", "Pampeago"),
            ("Selftime Campanil", "red", "short", "Pampeago"),
            ("Campanil", "blue", "medium", "Pampeago"),
            ("Campo Scuola Latemar", "blue", "short", "Pampeago"),
            ("Val Todesca", "red", "long", "Pampeago"),
            ("Prà Erto", "black", "medium", "Pampeago"),
            ("Panoramica", "blue", "medium", "Pampeago"),
            ("Agnello", "red", "very long", "Pampeago"),
            ("Variante Muro Agnello", "black", "short", "Pampeago"),
            ("Raccordo Agnello-Tresca", "red", "medium", "Pampeago"),
            ("Naturale Agnello", "red", "medium", "Pampeago"),
            ("Variante Naturale Allenamento", "black", "short", "Pampeago"),
            ("Tresca", "red", "very long", "Pampeago"),
            ("Variante Dossi", "black", "short", "Pampeago"),
            ("Variante Muro Tresca", "black", "short", "Pampeago"),
            ("Variante Val della Pigna", "red", "short", "Pampeago"),
            ("Residenza", "red", "long", "Pampeago"),
            ("Cinque Nazioni", "red", "very long", "Predazzo"),
            ("Variante Cinque Nazioni", "red", "short", "Predazzo"),
            ("Variante Slalom", "black", "short", "Predazzo"),
            ("Torre di Pisa", "black", "long", "Predazzo"),
            ("Campo Scuola Gardoné", "blue", "short", "Predazzo"),
            ("Pala di Santa Plateau", "freeride", "medium", "Pampeago"),
            ("Naturale Agnello (Off-piste)", "freeride", "medium", "Pampeago"),
        ]

        # Create model objects
        for slope_data in slopes_data:
            slope_obj = SlopeModel(
                slope_data[0], slope_data[1], slope_data[2], slope_data[3])
            self.slopes.append(slope_obj)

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
            for slope_obj in self.slopes:
                writer.writerow(slope_obj.__dict__)

        return f"CSV file '{csv_filename}' created successfully with {len(self.slopes)} rows."
