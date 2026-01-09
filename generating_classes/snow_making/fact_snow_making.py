from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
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

    def generate_data(self, dim_date=None, dim_snow_machine=None, dim_water_source=None,
                      dim_energy_source=None, date_weather_obj=None, dim_weather=None):
        """
        Generate snow making data with realistic patterns:
        - Only operates when temperature is below 0°C (cold, very cold, extremely cold)
        - Cheaper energy prices during night (20:00-06:00)
        - Colder temperatures = more efficient energy consumption
        - Water usage per m³ is constant regardless of temperature
        - More production before resort opening and during low snow periods

        Args:
            dim_date: Optional DimDate object to use instead of reading CSV
            dim_snow_machine: Optional DimSnowMachine object to use instead of reading CSV
            dim_water_source: Optional DimWaterSource object to use instead of reading CSV
            dim_energy_source: Optional DimEnergySource object to use instead of reading CSV
            date_weather_obj: Optional DateWeather object to use instead of reading CSV
            dim_weather: Optional DimWeather object to use instead of reading CSV
        """
        self.snow_making_records = []
        snow_making_id = 1

        # Load dimension data - use provided objects or fall back to CSV
        dates = self._load_dates(dim_date)
        machines = self._load_machines(dim_snow_machine)
        water_sources = self._load_water_sources(dim_water_source)
        energy_sources = self._load_energy_sources(dim_energy_source)
        date_weather = self._load_date_weather(date_weather_obj)
        weather_data = self._load_weather_data(dim_weather)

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
            price_per_kwh = night_price_per_kwh if is_night else day_price_per_kwh

            # Calculate production multiplier based on season needs
            production_multiplier = self._calculate_production_multiplier(
                date_entry, weather_info)

            # Energy efficiency based on temperature (colder = more efficient)
            energy_efficiency = self._calculate_energy_efficiency(temperature)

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

                # Snow produced (m³)
                snow_produced = machine['max_snow_production_m3_per_hour'] * \
                    duration_hours * capacity_utilization

                # Water used (liters) - proportional to snow produced
                water_used = snow_produced * liters_per_m3

                # Energy consumed (kWh) - affected by efficiency
                base_energy = machine['max_energy_consumption_kwh_per_hour'] * \
                    duration_hours * capacity_utilization
                energy_consumed = base_energy * energy_efficiency

                # Costs
                total_water_cost = water_used * price_per_liter_water
                total_energy_cost = energy_consumed * price_per_kwh
                total_cost = total_water_cost + total_energy_cost

                # Cost per m³
                cost_per_m3 = total_cost / snow_produced if snow_produced > 0 else 0

                # Select random water and energy source
                water_source_id = random.choice(water_sources)
                energy_source_id = random.choice(energy_sources)

                # Create snow making record
                record = {
                    'snow_making_id': snow_making_id,
                    'date_id': date_entry['date_id'],
                    'machine_id': machine['machine_id'],
                    'water_source_id': water_source_id,
                    'energy_source_id': energy_source_id,
                    'weather_id': weather_id,
                    'snow_produced_m3': round(snow_produced, 2),
                    'volume_water_used_liters': round(water_used, 2),
                    'energy_consumed_kwh': round(energy_consumed, 2),
                    'price_per_liter': round(price_per_liter_water, 4),
                    'price_per_kwh': round(price_per_kwh, 4),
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

    def _calculate_energy_efficiency(self, temperature):
        """
        Colder temperatures = more efficient snow making.
        Returns efficiency factor (lower = more efficient).
        """
        efficiency = {
            "extremely cold": 0.75,  # Very efficient (< -15°C)
            "very cold": 0.85,       # Efficient (-15°C to -8°C)
            "cold": 1.0,             # Normal efficiency (-8°C to 0°C)
        }
        return efficiency.get(temperature, 1.0)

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

    def _load_dates(self, dim_date=None):
        """Load date dimension data from object or CSV."""
        if dim_date is not None:
            return [{
                'date_id': d.date_id,
                'hour': d.hour,
                'minute_quarter': d.minute_quarter,
                'day': d.day,
                'month': d.month,
                'year': d.year,
                'is_weekend': d.is_weekend,
                'is_holiday': d.is_holiday,
                'season_type': d.season_type
            } for d in dim_date.dates]

        dates = []
        with open('generated_data/dim_date.csv', 'r', encoding='utf-8') as f:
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

    def _load_machines(self, dim_snow_machine=None):
        """Load snow machine dimension data from object or CSV."""
        if dim_snow_machine is not None:
            return [{
                'machine_id': m.machine_id,
                'slope_id': m.slope_id,
                'max_water_consumption_liters_per_hour': m.max_water_consumption_liters_per_hour,
                'max_energy_consumption_kwh_per_hour': m.max_energy_consumption_kwh_per_hour,
                'max_snow_production_m3_per_hour': m.max_snow_production_m3_per_hour
            } for m in dim_snow_machine.snow_machines]

        machines = []
        with open('generated_data/dim_snow_machine.csv', 'r', encoding='utf-8') as f:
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

    def _load_water_sources(self, dim_water_source=None):
        """Load water source IDs from object or CSV."""
        if dim_water_source is not None:
            return [w.water_source_id for w in dim_water_source.water_sources]

        water_source_ids = []
        with open('generated_data/dim_water_source.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                water_source_ids.append(int(row['water_source_id']))
        return water_source_ids

    def _load_energy_sources(self, dim_energy_source=None):
        """Load energy source IDs from object or CSV."""
        if dim_energy_source is not None:
            return [e.energy_source_id for e in dim_energy_source.energy_sources]

        energy_source_ids = []
        with open('generated_data/dim_energy_source.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                energy_source_ids.append(int(row['energy_source_id']))
        return energy_source_ids

    def _load_date_weather(self, date_weather_obj=None):
        """Load date-weather mapping with both weather_id and condition_id from object or CSV."""
        if date_weather_obj is not None:
            return {dw.date_id: {
                'weather_id': dw.weather_id,
                'condition_id': dw.weather_condition_id
            } for dw in date_weather_obj.date_weathers}

        date_weather = {}
        with open('generated_data/date_weather.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_weather[int(row['date_id'])] = {
                    'weather_id': int(row['weather_id']),
                    'condition_id': int(row['weather_condition_id'])
                }
        return date_weather

    def _load_weather_data(self, dim_weather=None):
        """Load weather dimension to get temperature and precipitation info from object or CSV."""
        if dim_weather is not None:
            return {w.weather_id: {
                'temperature': w.temperature,
                'precipitation': w.precipitation,
                'wind_speed': w.wind_speed,
                'humidity': w.humidity,
                'sunshine': w.sunshine
            } for w in dim_weather.weathers}

        weather_data = {}
        with open('generated_data/dim_weather.csv', 'r', encoding='utf-8') as f:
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
