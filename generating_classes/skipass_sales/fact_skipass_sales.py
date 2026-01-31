from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.skipass_sales.fact_skipass_sales_model import FactSkipassSalesModel
from utils.exceptions import MissingDependencyError, InvalidDataError
import csv
import os
import random
from typing import List, Dict, Any


class FactSkipassSales(SchemaComponent):
    def __init__(self):
        name = "fact_skipass_sales"
        columns = [
            # Keys
            Column("sale_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("date_id", "INTEGER", "NOT NULL REFERENCES dim_date(date_id)"),
            Column("customer_id", "INTEGER",
                   "NOT NULL REFERENCES dim_customer(customer_id)"),
            Column("cash_desk_id", "INTEGER",
                   "NOT NULL REFERENCES dim_cash_desk(cash_desk_id)"),
            Column("skipass_type_id", "INTEGER",
                   "NOT NULL REFERENCES dim_skipass_type(skipass_type_id)"),
            Column("sales_channel_id", "INTEGER",
                   "NOT NULL REFERENCES dim_sales_channel(sales_channel_id)"),
            Column("weather_condition_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather_condition(weather_condition_id)"),
            # Measures
            # total revenue (ticket price * (100 - discount)%) * quantity (if we have quantity)
            Column("total_revenue", "DECIMAL", "NOT NULL"),
            Column("discount_percentage", "DECIMAL", "NOT NULL"),
            Column("discount_amount", "DECIMAL", "NOT NULL"),
            Column("price", "DECIMAL", "NOT NULL"),
            Column("tickets_sold", "INTEGER", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.sales: List[FactSkipassSalesModel] = []

    def generate_data(self) -> str:
        """
        Generate skipass sales data with realistic patterns.

        Always reads from CSV files to ensure data independence and allow
        individual table generation.

        Features:
        - More sales around holidays (especially Dec 24 - Jan 6)
        - More sales during February holidays
        - More sales during peak season
        - More sales when weather is better (conditions 1-3)
        - Less sales when weather is poor (conditions 4-6)
        - Sales only during operating hours (8:00-17:00)

        Returns:
            Success message with record count

        Raises:
            MissingDependencyError: If required dimension CSV files don't exist
            InvalidDataError: If CSV data is corrupted
        """
        FactSkipassSalesModel._id_counter = 1
        self.sales = []

        # Load dimension data from CSV files
        try:
            dates = self._load_dates()
            customers = self._load_customers()
            cash_desks = self._load_cash_desks()
            pass_types = self._load_pass_types()
            sales_channels = self._load_sales_channels()
            date_weather = self._load_date_weather()
        except MissingDependencyError:
            raise
        except Exception as e:
            raise InvalidDataError(f"Failed to load dimension data: {e}")

        print(f"Generating skipass sales data...")
        print(f"Date entries: {len(dates)}")
        print(f"Customers: {len(customers)}")

        # Filter dates for customer purchases (only after opening and during operating hours)
        valid_purchase_dates = [
            d for d in dates
            if d['hour'] >= 8 and d['hour'] <= 17 and
            not (d['month'] == 11 and d['day'] < 28)
        ]

        print(f"Valid purchase dates: {len(valid_purchase_dates)}")

        # Base prices for pass types (in euros) - Normal Season
        normal_season_prices = {
            1: 61.0,   # Day Pass
            2: 116.0,  # 2-Day Pass
            3: 165.0,  # 3-Day Pass
            4: 208.0,  # 4-Day Pass
            5: 245.0,  # 5-Day Pass
            6: 276.0,  # 6-Day Pass
            7: 302.0,  # 7-Day Pass
        }
        # Extended passes with calculated pricing
        for i in range(8, 22):
            normal_season_prices[i] = 302.0 + (i - 7) * 18.0

        normal_season_prices[22] = 31.0   # Half-Day Pass
        normal_season_prices[23] = 45.0   # Local Day Pass (Italy only)
        normal_season_prices[24] = 25.0   # Night Skiing Pass
        normal_season_prices[25] = 25.0   # Toboggan Pass
        normal_season_prices[26] = 850.0  # Seasonal Pass (always 850€)

        # Base prices for pass types (in euros) - High Season
        high_season_prices = {
            1: 69.0,   # Day Pass
            2: 131.0,  # 2-Day Pass
            3: 186.0,  # 3-Day Pass
            4: 235.0,  # 4-Day Pass
            5: 277.0,  # 5-Day Pass
            6: 312.0,  # 6-Day Pass
            7: 341.0,  # 7-Day Pass
        }
        # Extended passes with calculated pricing
        for i in range(8, 22):
            high_season_prices[i] = 341.0 + (i - 7) * 20.0

        high_season_prices[22] = 35.0   # Half-Day Pass
        high_season_prices[23] = 51.0   # Local Day Pass (Italy only)
        high_season_prices[24] = 28.0   # Night Skiing Pass
        high_season_prices[25] = 28.0   # Toboggan Pass
        high_season_prices[26] = 850.0  # Seasonal Pass (always 850€)

        # STEP 1: Ensure every customer has at least one purchase
        print(f"Ensuring every customer has at least one purchase...")
        customer_purchase_count = 0

        for customer in customers:
            # Select a random date for this customer's purchase (after opening)
            date_entry = random.choice(valid_purchase_dates)

            # Get weather condition for this date
            weather_cond_id = date_weather.get(date_entry['date_id'], 3)

            # Select pass type
            pass_type_id = self._select_pass_type(
                date_entry, customer['country'])

            # Select sales channel
            # Seasonal passes: never online
            if pass_type_id == 26:
                channel_id = 2  # Cash desk only
            else:
                channel_id = random.choices([2, 1, 3], weights=[60, 30, 10])[0]

            # Select cash desk
            if channel_id == 2:
                cash_desk_id = random.choice(cash_desks)
            else:
                cash_desk_id = 1

            # Select appropriate price
            if date_entry['season_type'] == 'peakseason':
                base_price = high_season_prices.get(pass_type_id, 69.0)
            else:
                base_price = normal_season_prices.get(pass_type_id, 61.0)

            # Special pricing for seasonal pass in November
            if pass_type_id == 26 and date_entry['month'] == 11:
                base_price = 500.0

            # Tickets sold
            tickets_sold = random.choices(
                [1, 2, 3, 4], weights=[70, 20, 7, 3])[0]

            # Calculate discount
            discount_pct = self._calculate_discount(channel_id, tickets_sold)
            discount_amount = base_price * (discount_pct / 100.0)
            final_price = base_price - discount_amount
            total_revenue = final_price * tickets_sold

            # Create sale record
            sale = FactSkipassSalesModel(
                date_id=date_entry['date_id'],
                sales_channel_id=channel_id,
                cash_desk_id=cash_desk_id,
                skipass_type_id=pass_type_id,
                customer_id=customer['customer_id'],
                weather_condition_id=weather_cond_id,
                total_revenue=round(total_revenue, 2),
                discount_percentage=round(discount_pct, 2),
                discount_amount=round(discount_amount, 2),
                price=round(base_price, 2),
                tickets_sold=tickets_sold
            )
            self.sales.append(sale)

            customer_purchase_count += 1
            if customer_purchase_count % 100000 == 0:
                print(
                    f"Progress: {customer_purchase_count}/{len(customers)} customers have purchases...")

        print(f"All {len(customers)} customers now have at least one purchase.")
        print(f"Generating additional random sales based on time patterns...")

        # STEP 2: Process each date entry to add additional random sales
        for date_entry in dates:
            # Only generate sales during operating hours (8:00-17:00)
            if date_entry['hour'] < 8 or date_entry['hour'] > 17:
                continue

            # Check if resort is open (opens Nov 28)
            is_before_opening = (
                date_entry['month'] == 11 and date_entry['day'] < 28)

            # Get weather condition for this date
            weather_cond_id = date_weather.get(date_entry['date_id'], 3)

            # Calculate sales volume multiplier based on various factors
            volume_multiplier = self._calculate_volume_multiplier(
                date_entry, weather_cond_id)

            # Before opening: significantly reduce volume (only seasonal pass pre-sales)
            if is_before_opening:
                volume_multiplier *= 0.05  # Only 5% of normal volume

            # Base sales per 15-min interval
            base_sales = 5
            num_sales = int(base_sales * volume_multiplier)

            # Add randomness (±30%)
            num_sales = max(1, int(num_sales * random.uniform(0.7, 1.3)))

            # Generate sales for this time slot
            for _ in range(num_sales):
                # Select random customer
                customer = random.choice(customers)

                # Select pass type (weighted by popularity, consider customer country)
                pass_type_id = self._select_pass_type(
                    date_entry, customer['country'])

                # Before opening: only seasonal passes allowed
                if is_before_opening and pass_type_id != 26:
                    continue  # Skip non-seasonal passes before opening

                # Select sales channel (60% cash-desk, 30% online, 10% third-party)
                # Before opening: only cash desk sales (local pre-sales)
                # Seasonal passes: never online
                if is_before_opening or pass_type_id == 26:
                    channel_id = 2  # Cash desk only
                else:
                    channel_id = random.choices(
                        [2, 1, 3], weights=[60, 30, 10])[0]

                # Select cash desk (only relevant if channel is cash-desk)
                if channel_id == 2:
                    cash_desk_id = random.choice(cash_desks)
                else:
                    # Online or third-party - assign to virtual desk
                    cash_desk_id = 1

                # Select appropriate price scheme based on season
                if date_entry['season_type'] == 'peakseason':
                    base_price = high_season_prices.get(pass_type_id, 69.0)
                else:
                    base_price = normal_season_prices.get(pass_type_id, 61.0)

                # Special pricing for seasonal pass: November early bird discount
                if pass_type_id == 26 and date_entry['month'] == 11:
                    base_price = 500.0  # Early bird price for November

                # Tickets sold (usually 1, occasionally 2-4 for families)
                tickets_sold = random.choices(
                    [1, 2, 3, 4], weights=[70, 20, 7, 3])[0]

                # Calculate discount
                discount_pct = self._calculate_discount(
                    channel_id, tickets_sold)

                discount_amount = base_price * (discount_pct / 100.0)
                final_price = base_price - discount_amount

                total_revenue = final_price * tickets_sold

                # Create sale record
                sale = FactSkipassSalesModel(
                    date_id=date_entry['date_id'],
                    sales_channel_id=channel_id,
                    cash_desk_id=cash_desk_id,
                    skipass_type_id=pass_type_id,
                    customer_id=customer['customer_id'],
                    weather_condition_id=weather_cond_id,
                    total_revenue=round(total_revenue, 2),
                    discount_percentage=round(discount_pct, 2),
                    discount_amount=round(discount_amount, 2),
                    price=round(base_price, 2),
                    tickets_sold=tickets_sold
                )
                self.sales.append(sale)

        # Write to CSV in batches
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        batch_size = 100000
        total_records = len(self.sales)

        print(
            f"Writing {total_records} sales records in batches of {batch_size}...")

        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for i in range(0, total_records, batch_size):
                batch = self.sales[i:i + batch_size]
                for sale in batch:
                    writer.writerow(sale.__dict__)

                written = min(i + batch_size, total_records)
                print(
                    f"Progress: {written}/{total_records} sales records written...")

        return f"CSV file '{csv_filename}' created successfully with {total_records} sales records."

    def _calculate_volume_multiplier(self, date_entry, weather_cond_id):
        """Calculate sales volume multiplier based on date and weather conditions."""
        multiplier = 1.0

        # Peak season boost (Dec 22 - Jan 6, Feb 15 - Mar 22)
        if date_entry['season_type'] == 'peakseason':
            multiplier *= 3.5

        # Christmas/New Year peak (Dec 24 - Jan 6) - THE BUSIEST PERIOD
        if (date_entry['month'] == 12 and date_entry['day'] >= 24) or \
           (date_entry['month'] == 1 and date_entry['day'] <= 6):
            multiplier *= 2.5

        # February holidays boost
        if date_entry['month'] == 2 and 15 <= date_entry['day'] <= 28:
            multiplier *= 2.0

        # Holiday boost
        if date_entry['is_holiday']:
            multiplier *= 2.0

        # Weekend boost
        if date_entry['is_weekend']:
            multiplier *= 1.5

        # Weather impact (1=perfect, 6=unsafe)
        weather_multipliers = {
            1: 1.5,   # Perfect - more people
            2: 1.3,   # Good
            3: 1.0,   # Fair - normal
            4: 0.6,   # Poor - fewer people
            5: 0.3,   # Stormy - very few
            6: 0.1    # Unsafe - almost none
        }
        multiplier *= weather_multipliers.get(weather_cond_id, 1.0)

        # Time of day impact (most sales in early morning)
        if date_entry['hour'] == 8:
            multiplier *= 2.5  # Peak sales at opening
        elif date_entry['hour'] == 9:
            multiplier *= 2.0
        elif date_entry['hour'] in [10, 11]:
            multiplier *= 1.5
        elif date_entry['hour'] in [12, 13]:
            multiplier *= 1.2
        elif date_entry['hour'] >= 16:
            multiplier *= 0.3  # Very few sales near closing

        return multiplier

    def _select_pass_type(self, date_entry, customer_country):
        """Select pass type based on season, date characteristics, and customer country."""
        # Day passes and seasonal passes are most popular
        # Peak season: more multi-day passes
        # Off-season: more single-day passes
        # Local pass (23) only for Italian customers, and only ~20% of them
        # Seasonal pass (26) only available from Nov 1 to Feb 1

        # Check if seasonal pass is available (Nov 1 - Feb 1)
        seasonal_pass_available = (
            (date_entry['month'] == 11) or  # November
            (date_entry['month'] == 12) or  # December
            (date_entry['month'] == 1) or   # January
            (date_entry['month'] == 2 and date_entry['day'] == 1)  # Feb 1 only
        )

        if date_entry['season_type'] == 'peakseason':
            # Peak season: more multi-day passes
            if seasonal_pass_available:
                pass_types = [1, 2, 3, 4, 5, 6, 7, 22, 26]
                weights = [25, 15, 12, 10, 8, 6, 4, 10, 10]
            else:
                # No seasonal pass available
                pass_types = [1, 2, 3, 4, 5, 6, 7, 22]
                weights = [27, 17, 13, 11, 9, 7, 5, 11]
        else:
            # Off-season: more single-day passes
            if seasonal_pass_available:
                pass_types = [1, 2, 3, 22, 26]
                weights = [40, 20, 10, 20, 10]
            else:
                # No seasonal pass available
                pass_types = [1, 2, 3, 22]
                weights = [45, 23, 12, 20]

        # Add local pass option for Italian customers (20% chance)
        if customer_country == 'Italy' and random.random() < 0.20:
            return 23  # Local Day Pass

        return random.choices(pass_types, weights=weights)[0]

    def _calculate_discount(self, channel_id, tickets_sold):
        """Calculate discount percentage based on channel and quantity."""
        discount = 0.0

        # Online booking discount (5%)
        if channel_id == 1:
            discount += 5.0

        # Group discount (10% for 4+ tickets)
        if tickets_sold >= 4:
            discount += 10.0

        return discount

    def _load_dates(self) -> List[Dict[str, Any]]:
        """
        Load date dimension data from CSV file.

        Returns:
            List of dictionaries containing date information

        Raises:
            MissingDependencyError: If dim_date.csv doesn't exist
        """
        csv_file = 'generated_data/dim_date.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        dates = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                dates.append({
                    'date_id': int(row['date_id']),
                    'hour': int(row['hour']),
                    'minute_quarter': int(row['minute_quarter']),
                    'day': int(row['day']),
                    'month': int(row['month']),
                    'year': int(row['year']),
                    'is_weekend': row['is_weekend'].lower() == 'true',
                    'is_holiday': row['is_holiday'].lower() == 'true',
                    'season_type': row['season_type']
                })
        return dates

    def _load_customers(self) -> List[Dict[str, Any]]:
        """
        Load customer dimension data from CSV file.

        Returns:
            List of dictionaries containing customer information

        Raises:
            MissingDependencyError: If dim_customer.csv doesn't exist
        """
        csv_file = 'generated_data/dim_customer.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        customers = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                customers.append({
                    'customer_id': int(row['customer_id']),
                    'segment_id': int(row['segment_id']),
                    'country': row['country_of_origin']
                })
        return customers

    def _load_cash_desks(self) -> List[int]:
        """
        Load cash desk IDs from CSV file.

        Returns:
            List of cash desk IDs

        Raises:
            MissingDependencyError: If dim_cash_desk.csv doesn't exist
        """
        csv_file = 'generated_data/dim_cash_desk.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        cash_desk_ids = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cash_desk_ids.append(int(row['cash_desk_id']))
        return cash_desk_ids

    def _load_pass_types(self) -> List[int]:
        """
        Load pass type IDs from CSV file.

        Returns:
            List of pass type IDs

        Raises:
            MissingDependencyError: If dim_skipass_type.csv doesn't exist
        """
        csv_file = 'generated_data/dim_skipass_type.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        pass_type_ids = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                pass_type_ids.append(int(row['skipass_type_id']))
        return pass_type_ids

    def _load_sales_channels(self) -> List[int]:
        """
        Load sales channel IDs from CSV file.

        Returns:
            List of sales channel IDs

        Raises:
            MissingDependencyError: If dim_sales_channel.csv doesn't exist
        """
        csv_file = 'generated_data/dim_sales_channel.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        channel_ids = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                channel_ids.append(int(row['sales_channel_id']))
        return channel_ids

    def _load_date_weather(self) -> Dict[int, int]:
        """
        Load date-weather mapping from CSV file.

        Returns:
            Dictionary mapping date_id to weather_condition_id

        Raises:
            MissingDependencyError: If date_weather.csv doesn't exist
        """
        csv_file = 'generated_data/date_weather.csv'

        if not os.path.exists(csv_file):
            raise MissingDependencyError(
                table_name=self.table_name,
                dependency=csv_file
            )

        date_weather = {}
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_weather[int(row['date_id'])] = int(
                    row['weather_condition_id'])
        return date_weather
