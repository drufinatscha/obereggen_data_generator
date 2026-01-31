from typing import List, Dict, Any
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from utils.exceptions import MissingDependencyError
import csv
import os
import random


class FactSnowMaking(SchemaComponent):
    def __init__(self):
        name = "fact_snow_making"
        columns = [
            # Keys
            Column("snow_making_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("date_id", "INTEGER", "NOT NULL REFERENCES dim_date(date_id)"),
            Column("machine_id", "INTEGER",
                   "NOT NULL REFERENCES dim_snow_machine(machine_id)"),
            Column("slope_id", "INTEGER",
                   "NOT NULL REFERENCES dim_slope(slope_id)"),
            Column("water_source_id", "INTEGER",
                   "NOT NULL REFERENCES dim_water_source(water_source_id)"),
            Column("energy_source_id", "INTEGER",
                   "NOT NULL REFERENCES dim_energy_source(energy_source_id)"),
            Column("weather_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather(weather_id)"),
            # Measures
            Column("snow_produced_m3", "DECIMAL", "NOT NULL"),
            Column("volume_water_used_liters", "DECIMAL", "NOT NULL"),
            Column("energy_consumed_kwh", "DECIMAL", "NOT NULL"),
            Column("price_per_liter", "DECIMAL", "NOT NULL"),
            Column("price_per_kwh", "DECIMAL", "NOT NULL"),
            Column("total_water_cost", "DECIMAL", "NOT NULL"),
            Column("total_energy_cost", "DECIMAL", "NOT NULL"),
            Column("total_cost", "DECIMAL", "NOT NULL"),
            Column("cost_per_m3_snow", "DECIMAL", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.snow_making_records = []

    def generate_data(self) -> str:
        """
        Generate snow making data with realistic patterns:
        - Only operates when temperature is below 0°C (cold, very cold, extremely cold)
        - Cheaper energy prices during night (20:00-06:00)
        - Colder temperatures = more efficient energy consumption
        - Water usage per m³ is constant regardless of temperature
        - More production before resort opening and during low snow periods

        Returns:
            str: Success message with record count

        Raises:
            MissingDependencyError: If required CSV files are missing
        """
        self.snow_making_records = []
        snow_making_id = 1

        # Load dimension data from CSV files
        dates = self._load_dates()
        machines = self._load_machines()
        water_sources = self._load_water_sources()
        energy_sources = self._load_energy_sources()
        date_weather = self._load_date_weather()
        weather_data = self._load_weather_data()

        print(f"Generating snow making data...")
        print(f"Date entries: {len(dates)}")
        print(f"Machines: {len(machines)}")

        # Pricing (euros)
        # Water: constant price per liter
        price_per_liter_water = 0.002  # 0.2 cents per liter

        # Energy: cheaper at night
        day_price_per_kwh = 0.25  # 25 cents per kWh
        night_price_per_kwh = 0.15  # 15 cents per kWh (40% cheaper)

        # Water consumption per m³ of snow (constant)
        liters_per_m3 = 400  # Approximately 400 liters per cubic meter of snow

        # Process each date entry
        for date_entry in dates:
            # Get weather for this date
            weather_id = date_weather.get(
                date_entry['date_id'], {}).get('weather_id', 1)
            weather_info = weather_data.get(weather_id, {})
            temperature = weather_info.get('temperature', 'mild')

            # Only make snow when temperature is below 0°C
            # Below 0°C: "extremely cold", "very cold", "cold"
            freezing_temps = ["extremely cold", "very cold", "cold"]
            if temperature not in freezing_temps:
                continue  # Skip - too warm for snowmaking

            # Determine if it's night time (cheaper energy)
            hour = date_entry['hour']
            is_night = (hour >= 20 or hour < 6)

            # Get target cost per m³ based on temperature conditions
            target_cost_per_m3 = self._get_target_cost_per_m3(temperature)

            # Calculate dynamic pricing to achieve target cost
            # Night operations get better prices (40% cheaper)
            price_multiplier = 0.6 if is_night else 1.0
            price_per_kwh = (
                day_price_per_kwh if not is_night else night_price_per_kwh) * price_multiplier
            price_per_liter_water = 0.002 * price_multiplier

            # Calculate production multiplier based on season needs
            production_multiplier = self._calculate_production_multiplier(
                date_entry, weather_info)

            # Calculate overall efficiency based on multiple weather factors
            weather_efficiency = self._calculate_weather_efficiency(
                temperature,
                weather_info.get('humidity', 'moderate'),
                weather_info.get('precipitation', 'moderate snow'),
                weather_info.get('sunshine', 'partly cloudy')
            )

            # Decide how many machines to run (not all machines run all the time)
            num_machines_running = self._calculate_running_machines(
                machines, production_multiplier)

            # Select which machines to run
            running_machines = random.sample(
                machines, min(num_machines_running, len(machines)))

            # Generate snow making records for each running machine
            for machine in running_machines:
                # Duration: 15 minutes per interval (0.25 hours)
                duration_hours = 0.25

                # Calculate production based on machine capacity
                # At optimal conditions, machine runs at 80-100% capacity
                capacity_utilization = random.uniform(
                    0.7, 1.0) * production_multiplier

                # Cap at 100% capacity
                capacity_utilization = min(1.0, capacity_utilization)

                # Snow produced (m³) - reduced by poor weather conditions
                # Lower weather_efficiency = better conditions = more snow
                # Higher weather_efficiency = worse conditions = less snow
                # Formula: production scales inversely with efficiency
                # Optimal (0.7): 1.43x production | Poor (1.3): 0.54x production
                production_boost = 1.0 / weather_efficiency
                snow_produced = machine['max_snow_production_m3_per_hour'] * \
                    duration_hours * capacity_utilization * production_boost

                # Water used (liters) - proportional to snow produced
                water_used = snow_produced * liters_per_m3

                # Energy consumed (kWh) - affected by weather efficiency
                base_energy = machine['max_energy_consumption_kwh_per_hour'] * \
                    duration_hours * capacity_utilization
                energy_consumed = base_energy * weather_efficiency

                # Costs - adjusted to match target cost per m³
                total_water_cost = water_used * price_per_liter_water
                total_energy_cost = energy_consumed * price_per_kwh
                base_cost = total_water_cost + total_energy_cost

                # Scale total cost to match target cost per m³ for temperature conditions
                target_total_cost = target_cost_per_m3 * snow_produced
                cost_adjustment_factor = target_total_cost / base_cost if base_cost > 0 else 1.0

                total_water_cost = total_water_cost * cost_adjustment_factor
                total_energy_cost = total_energy_cost * cost_adjustment_factor
                total_cost = total_water_cost + total_energy_cost

                # Recalculate actual prices based on adjusted costs
                actual_price_per_liter = total_water_cost / \
                    water_used if water_used > 0 else price_per_liter_water
                actual_price_per_kwh = total_energy_cost / \
                    energy_consumed if energy_consumed > 0 else price_per_kwh

                # Cost per m³ - now matches target
                cost_per_m3 = total_cost / snow_produced if snow_produced > 0 else 0

                # Select random water and energy source
                water_source_id = random.choice(water_sources)
                energy_source_id = random.choice(energy_sources)

                # Create snow making record
                record = {
                    'snow_making_id': snow_making_id,
                    'date_id': date_entry['date_id'],
                    'machine_id': machine['machine_id'],
                    'slope_id': machine['slope_id'],
                    'water_source_id': water_source_id,
                    'energy_source_id': energy_source_id,
                    'weather_id': weather_id,
                    'snow_produced_m3': round(snow_produced, 2),
                    'volume_water_used_liters': round(water_used, 2),
                    'energy_consumed_kwh': round(energy_consumed, 2),
                    'price_per_liter': round(actual_price_per_liter, 4),
                    'price_per_kwh': round(actual_price_per_kwh, 4),
                    'total_water_cost': round(total_water_cost, 2),
                    'total_energy_cost': round(total_energy_cost, 2),
                    'total_cost': round(total_cost, 2),
                    'cost_per_m3_snow': round(cost_per_m3, 2)
                }
                self.snow_making_records.append(record)
                snow_making_id += 1

        # Write to CSV in batches
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        batch_size = 100000
        total_records = len(self.snow_making_records)

        print(
            f"Writing {total_records} snow making records in batches of {batch_size}...")

        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for i in range(0, total_records, batch_size):
                batch = self.snow_making_records[i:i + batch_size]
                for record in batch:
                    writer.writerow(record)

                written = min(i + batch_size, total_records)
                print(
                    f"Progress: {written}/{total_records} snow making records written...")

        return f"CSV file '{csv_filename}' created successfully with {total_records} snow making records."

    def _calculate_production_multiplier(self, date_entry, weather_info):
        """
        Calculate how much snow production is needed.
        More production before resort opening and during dry periods.
        """
        multiplier = 0.3  # Base production

        # Before resort opening (Nov 1-27): heavy snowmaking to prepare slopes
        if date_entry['month'] == 11 and date_entry['day'] < 28:
            multiplier = 1.0  # Maximum production

        # Early season (Nov 28 - Dec 15): still building base
        elif date_entry['month'] == 11 or (date_entry['month'] == 12 and date_entry['day'] < 15):
            multiplier = 0.8

        # Peak season with low natural snow: increase production
        precipitation = weather_info.get('precipitation', 'moderate snow')
        if date_entry['season_type'] == 'peakseason':
            if 'none' in precipitation or 'light' in precipitation:
                multiplier = 0.7  # Need to supplement
            else:
                multiplier = 0.2  # Natural snow is sufficient

        # Night time: prefer night production (cheaper energy)
        hour = date_entry['hour']
        if hour >= 20 or hour < 6:
            multiplier *= 1.5  # Boost night production

        return min(1.0, multiplier)

    def _calculate_weather_efficiency(self, temperature, humidity, precipitation, sunshine):
        """
        Calculate overall efficiency based on multiple weather factors.
        Best conditions: very cold temperature, low humidity, dry, clear skies.
        Returns efficiency factor (lower = more efficient).
        """
        # Temperature efficiency: "very cold" is optimal
        temp_efficiency = {
            "very cold": 0.70,        # Optimal (-15°C to -8°C)
            "cold": 0.85,             # Less efficient (-8°C to 0°C)
            # Less efficient (< -15°C, too cold can cause issues)
            "extremely cold": 0.90,
        }
        temp_factor = temp_efficiency.get(temperature, 1.0)

        # Humidity efficiency: lower is better
        humidity_efficiency = {
            "very low": 0.85,        # Excellent
            "low": 0.90,             # Good
            "moderate": 1.0,         # Normal
            "high": 1.15,            # Poor
            "very high": 1.30,       # Very poor
        }
        humidity_factor = humidity_efficiency.get(humidity, 1.0)

        # Precipitation efficiency: dry conditions are best
        precip_factor = 0.85  # Default: dry/clear
        if 'none' in precipitation.lower() or 'clear' in precipitation.lower():
            precip_factor = 0.85  # Excellent - dry conditions
        elif 'light' in precipitation.lower():
            precip_factor = 0.95  # Good
        elif 'moderate' in precipitation.lower():
            precip_factor = 1.05  # Slightly worse
        elif 'heavy' in precipitation.lower():
            precip_factor = 1.20  # Poor - competing with natural precipitation

        # Sunshine efficiency: less clouds (more sunshine) is better
        sunshine_efficiency = {
            "sunny": 0.85,           # Excellent - clear skies
            "mostly sunny": 0.90,    # Good
            "partly cloudy": 1.0,    # Normal
            "mostly cloudy": 1.10,   # Poor
            "overcast": 1.20,        # Very poor
        }
        sunshine_factor = sunshine_efficiency.get(sunshine, 1.0)

        # Combine all factors (multiply them together)
        overall_efficiency = temp_factor * \
            humidity_factor * precip_factor * sunshine_factor

        return overall_efficiency

    def _get_target_cost_per_m3(self, temperature):
        """
        Get target cost per m³ based on temperature conditions.
        Based on wet bulb temperature ranges and snowmaking efficiency.

        Temperature mapping to cost ranges:
        - cold (-3°C to 0°C): Marginal conditions → €4.50-€6.00
        - very cold (-9°C to -16°C): Good to Ideal conditions → €1.50-€4.00
        - extremely cold (< -18°C): Extreme cold → €2.50-€3.50
        """
        if temperature == "cold":  # -3°C to 0°C (Marginal)
            return random.uniform(4.50, 6.00)
        elif temperature == "very cold":  # -9°C to -16°C (Good to Ideal)
            # Split into two sub-ranges for more realism
            # -9°C to -11°C: Good (€2.50-€4.00)
            # -12°C to -16°C: Ideal (€1.50-€2.50)
            # Average across the range
            return random.uniform(1.50, 4.00)
        elif temperature == "extremely cold":  # < -18°C (Extreme cold)
            return random.uniform(2.50, 3.50)
        else:
            return 3.00  # Default fallback

    def _calculate_running_machines(self, machines, production_multiplier):
        """
        Determine how many machines should be running.
        Higher production needs = more machines.
        """
        total_machines = len(machines)

        if production_multiplier >= 0.8:
            # High production: 70-100% of machines
            return int(total_machines * random.uniform(0.7, 1.0))
        elif production_multiplier >= 0.5:
            # Medium production: 40-70% of machines
            return int(total_machines * random.uniform(0.4, 0.7))
        elif production_multiplier >= 0.3:
            # Low production: 20-40% of machines
            return int(total_machines * random.uniform(0.2, 0.4))
        else:
            # Very low production: 10-20% of machines
            return max(1, int(total_machines * random.uniform(0.1, 0.2)))

    def _load_dates(self) -> List[Dict[str, Any]]:
        """Load date dimension data from CSV.

        Returns:
            List of date dictionaries

        Raises:
            MissingDependencyError: If dim_date.csv is missing
        """
        csv_path = 'generated_data/dim_date.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_date first."
            )

        dates = []
        with open(csv_path, 'r', encoding='utf-8') as f:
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

    def _load_machines(self) -> List[Dict[str, Any]]:
        """Load snow machine dimension data from CSV.

        Returns:
            List of machine dictionaries

        Raises:
            MissingDependencyError: If dim_snow_machine.csv is missing
        """
        csv_path = 'generated_data/dim_snow_machine.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_snow_machine first."
            )

        machines = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                machines.append({
                    'machine_id': int(row['machine_id']),
                    'slope_id': int(row['slope_id']),
                    'max_water_consumption_liters_per_hour': float(row['max_water_consumption_liters_per_hour']),
                    'max_energy_consumption_kwh_per_hour': float(row['max_energy_consumption_kwh_per_hour']),
                    'max_snow_production_m3_per_hour': float(row['max_snow_production_m3_per_hour'])
                })
        return machines

    def _load_water_sources(self) -> List[int]:
        """Load water source IDs from CSV.

        Returns:
            List of water source IDs

        Raises:
            MissingDependencyError: If dim_water_source.csv is missing
        """
        csv_path = 'generated_data/dim_water_source.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_water_source first."
            )

        water_source_ids = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                water_source_ids.append(int(row['water_source_id']))
        return water_source_ids

    def _load_energy_sources(self) -> List[int]:
        """Load energy source IDs from CSV.

        Returns:
            List of energy source IDs

        Raises:
            MissingDependencyError: If dim_energy_source.csv is missing
        """
        csv_path = 'generated_data/dim_energy_source.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_energy_source first."
            )

        energy_source_ids = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                energy_source_ids.append(int(row['energy_source_id']))
        return energy_source_ids

    def _load_date_weather(self) -> Dict[int, Dict[str, int]]:
        """Load date-weather mapping with both weather_id and condition_id from CSV.

        Returns:
            Dictionary mapping date_id to weather info

        Raises:
            MissingDependencyError: If date_weather.csv is missing
        """
        csv_path = 'generated_data/date_weather.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate date_weather first."
            )

        date_weather = {}
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_weather[int(row['date_id'])] = {
                    'weather_id': int(row['weather_id']),
                    'condition_id': int(row['weather_condition_id'])
                }
        return date_weather

    def _load_weather_data(self) -> Dict[int, Dict[str, str]]:
        """Load weather dimension to get temperature and precipitation info from CSV.

        Returns:
            Dictionary mapping weather_id to weather attributes

        Raises:
            MissingDependencyError: If dim_weather.csv is missing
        """
        csv_path = 'generated_data/dim_weather.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_weather first."
            )

        weather_data = {}
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                weather_data[int(row['weather_id'])] = {
                    'temperature': row['temperature'],
                    'precipitation': row['precipitation'],
                    'wind_speed': row['wind_speed'],
                    'humidity': row['humidity'],
                    'sunshine': row['sunshine']
                }
        return weather_data
