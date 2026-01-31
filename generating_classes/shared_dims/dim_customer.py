import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.shared.customer_model import CustomerModel
from faker import Faker
import random


class DimCustomer(SchemaComponent):
    def __init__(self):
        name = "dim_customer"
        columns = [
            Column("customer_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("segment_id", "INTEGER",
                   "NOT NULL REFERENCES dim_customer_segment(segment_id)"),
            Column("first_name", "VARCHAR", "NOT NULL"),
            Column("last_name", "VARCHAR", "NOT NULL"),
            Column("birth_date", "DATE", "NOT NULL"),
            Column("customer_type", "VARCHAR", "NOT NULL"),
            Column("country_of_origin", "VARCHAR"),
        ]
        super().__init__(name, columns)

        self.fakers = {
            "Italy": Faker("it_IT"),
            "Germany": Faker("de_DE"),
            "Austria": Faker("de_AT"),
            "Switzerland": Faker("de_CH"),
            "France": Faker("fr_FR"),
            "Other": Faker("en_US")
        }

        self.customers = []

    def generate_data(self) -> str:
        """
        Generates 1,000,000 customers with realistic weighted distribution for countries 
        and pass types, saving directly to CSV in batches to optimize memory.
        """
        count = 1000000
        CustomerModel._id_counter = 1
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        countries = list(self.fakers.keys())
        country_weights = [40, 30, 15, 5, 5, 5]

        # Range: (min_age, max_age), Weight
        age_ranges = [
            ((5, 12), 10),   # Children (10%)
            ((13, 17), 12),  # Juniors (12%)
            ((18, 25), 18),  # Young Adults (18%)
            ((26, 45), 35),  # Adults - Peak (35%)
            ((46, 60), 15),  # Adults - Older (15%)
            ((61, 75), 8),   # Seniors (8%)
            ((76, 90), 2)    # Elderly (2%)
        ]

        # Unzip for random.choices
        age_brackets = [r[0] for r in age_ranges]
        age_weights = [r[1] for r in age_ranges]

        # Open file and setup CSV writer
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            batch = []
            batch_size = 10000  # Write to disk every 10k rows

            print(f"Starting generation of {count} records...")

            for i in range(1, count + 1):
                # Pick country and localized faker
                country = random.choices(
                    countries, weights=country_weights, k=1)[0]
                localized_faker = self.fakers[country]

                # Generate identity
                first_name = localized_faker.first_name()
                last_name = localized_faker.last_name()
                # Pick a believable age bracket
                selected_range = random.choices(
                    age_brackets, weights=age_weights, k=1)[0]

                # Pick a specific age within that bracket
                age = random.randint(selected_range[0], selected_range[1])

                # Randomize month and day for the birth_date
                birth_date = localized_faker.date_of_birth(
                    minimum_age=age, maximum_age=age)

                # Determine age group index
                if age < 13:
                    age_group_index, cust_type = 1, "child"
                elif age < 18:
                    age_group_index, cust_type = 2, "junior"
                elif age < 40:
                    age_group_index, cust_type = 3, "young adult"
                elif age < 65:
                    age_group_index, cust_type = 4, "adult"
                else:
                    age_group_index, cust_type = 5, "senior"

                # Pass Selection Logic
                if country == "Italy":
                    # Locals: More Seasonal (26), Day (1), Half-day (22), and Local (23)
                    pass_weights = {
                        1: 25, 26: 35, 23: 15, 22: 10, 2: 5, 5: 3, 6: 2, 7: 2, 24: 2, 25: 1
                    }
                else:
                    # Tourists: More Multi-day (6-day is standard ski week), no Local pass
                    pass_weights = {
                        1: 15, 26: 5, 6: 25, 7: 15, 5: 15, 2: 10, 22: 5, 24: 5, 25: 5
                    }

                # Assign negligible weights for rare long-duration passes (8-21 days)
                for p in range(8, 22):
                    pass_weights[p] = 0.1

                pass_category = random.choices(list(pass_weights.keys()),
                                               weights=list(pass_weights.values()), k=1)[0]

                # Calculate segment_id
                segment_id = (pass_category - 1) * 5 + age_group_index

                # Create Entity Object and convert to dict
                new_customer = CustomerModel(
                    segment_id=segment_id,
                    first_name=first_name,
                    last_name=last_name,
                    birth_date=birth_date,
                    customer_type=cust_type,
                    country_of_origin=country
                )
                batch.append(new_customer.__dict__)

                # Batch Processing: Write to file to save RAM
                if i % batch_size == 0:
                    writer.writerows(batch)
                    batch = []
                    if i % 100000 == 0:
                        print(f"Progress: {i}/{count} rows generated...")

            # Write any remaining rows in the final batch
            if batch:
                writer.writerows(batch)

        return f"CSV file '{csv_filename}' created successfully with {count} rows."
