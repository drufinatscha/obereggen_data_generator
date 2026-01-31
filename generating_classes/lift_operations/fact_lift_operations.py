from typing import List, Dict, Any
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.lift_operations.fact_lift_operations_model import FactLiftOperationsModel
from utils.exceptions import MissingDependencyError
import csv
import os
import random


class FactLiftOperations(SchemaComponent):
    def __init__(self):
        name = "fact_lift_operations"
        columns = [
            Column("lift_operation_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("date_id", "INTEGER", "NOT NULL REFERENCES dim_date(date_id)"),
            Column("lift_id", "INTEGER", "NOT NULL REFERENCES dim_lift(lift_id)"),
            Column("weather_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather(weather_id)"),
            Column("slope_id", "INTEGER",
                   "NOT NULL REFERENCES dim_slope(slope_id)"),
            Column("segment_id", "INTEGER",
                   "NOT NULL REFERENCES dim_customer_segment(segment_id)"),
            # peak times will have higher total_duration_minutes
            Column("total_duration_minutes", "INTEGER", "NOT NULL"),
            # utilization_percentage ranges from 0 to 100,
            # higher utilization_percentage means higher total_duration_minutes
            # peak times will have higher utilization_percentage (9:00-11:00)
            Column("utilization_percentage", "INTEGER", "NOT NULL"),
        ]
        super().__init__(name, columns)
        self.lift_operations = []

    def generate_data(self) -> str:
        """
        Generate lift operations data - one entry per ride per person.
        - More rides during good weather, high season, weekends, holidays
        - Higher utilization and duration during peak times (morning, midday)
        - Duration must be >= lift's base duration (with queue time added during busy periods)
        - Operates during ski hours (8:30-16:30)

        Returns:
            str: Success message with record count

        Raises:
            MissingDependencyError: If required CSV files are missing
        """
        FactLiftOperationsModel._lift_operation_id_counter = 1
        self.lift_operations = []

        # Load dimension data from CSV files
        dates = self._load_dates()
        lifts = self._load_lifts()
        slopes = self._load_slopes()
        segments = self._load_customer_segments()
        date_weather = self._load_date_weather()

        # Create lift-to-slopes mapping (lifts connect to specific slopes)
        lift_slope_map = self._create_lift_slope_mapping(lifts, slopes)

        print(f"Generating lift operations data...")
        print(f"Date entries: {len(dates)}")
        print(f"Lifts: {len(lifts)}")
        print(f"Slopes: {len(slopes)}")
        print(f"Processing date entries and generating ride records...")

        total_dates = len(dates)
        date_counter = 0
        records_generated = 0

        # Process each date entry
        for date_entry in dates:
            date_counter += 1

            # Progress message every 1000 dates
            if date_counter % 1000 == 0:
                print(
                    f"Progress: Processed {date_counter}/{total_dates} dates, generated {records_generated:,} ride records...")

            # Skip dates before resort opening (November 28)
            if date_entry['month'] == 11 and date_entry['day'] < 28:
                continue

            # Only generate operations during ski hours (8:30-16:30)
            if date_entry['hour'] < 8 or date_entry['hour'] > 16:
                continue
            if date_entry['hour'] == 8 and date_entry['minute_quarter'] < 30:
                continue
            if date_entry['hour'] == 16 and date_entry['minute_quarter'] > 30:
                continue

            # Get weather for this date
            weather_id = date_weather.get(
                date_entry['date_id'], {}).get('weather_id', 1)
            weather_cond_id = date_weather.get(
                date_entry['date_id'], {}).get('condition_id', 3)

            # Calculate number of riders for this time slot
            volume_multiplier = self._calculate_volume_multiplier(
                date_entry, weather_cond_id)

            # Base riders per 15-min interval per lift
            base_riders_per_lift = 30
            num_riders = int(base_riders_per_lift * volume_multiplier)

            # Add randomness (±25%)
            num_riders = max(5, int(num_riders * random.uniform(0.75, 1.25)))

            # Calculate utilization percentage for this time slot
            utilization_pct = self._calculate_utilization(
                date_entry, weather_cond_id, volume_multiplier)

            # Generate rides for each lift
            for lift in lifts:
                # Number of rides for this specific lift varies
                lift_riders = int(num_riders * random.uniform(0.8, 1.2))

                for _ in range(lift_riders):
                    # Select customer segment (weighted by popularity)
                    segment_id = random.choice(segments)

                    # Select slope connected to this lift
                    connected_slopes = lift_slope_map.get(lift['lift_id'], [1])
                    slope_id = random.choice(connected_slopes)

                    # Calculate actual duration (base + queue time)
                    total_duration = self._calculate_duration(
                        lift['duration_minutes'], utilization_pct)

                    # Create lift operation record
                    operation = FactLiftOperationsModel(
                        date_id=date_entry['date_id'],
                        lift_id=lift['lift_id'],
                        weather_id=weather_id,
                        slope_id=slope_id,
                        segment_id=segment_id,
                        total_duration_minutes=total_duration,
                        utilization_percentage=utilization_pct
                    )
                    self.lift_operations.append(operation)
                    records_generated += 1

        print(
            f"Completed: Generated {records_generated:,} total ride records.")

        # Write to CSV in batches
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"

        batch_size = 1000000
        total_records = len(self.lift_operations)

        print(
            f"Writing {total_records} lift operation records in batches of {batch_size}...")

        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for i in range(0, total_records, batch_size):
                batch = self.lift_operations[i:i + batch_size]
                for operation in batch:
                    writer.writerow(operation.__dict__)

                written = min(i + batch_size, total_records)
                print(
                    f"Progress: {written}/{total_records} lift operation records written...")

        return f"CSV file '{csv_filename}' created successfully with {total_records} lift operation records."

    def _calculate_volume_multiplier(self, date_entry, weather_cond_id):
        """Calculate rider volume multiplier based on date and weather."""
        multiplier = 1.0

        # Peak season boost (Dec 22 - Jan 6, Feb 15 - Mar 22)
        if date_entry['season_type'] == 'peakseason':
            multiplier *= 4.0

        # Christmas/New Year peak (Dec 24 - Jan 6) - BUSIEST PERIOD
        if (date_entry['month'] == 12 and date_entry['day'] >= 24) or \
           (date_entry['month'] == 1 and date_entry['day'] <= 6):
            multiplier *= 3.0

        # February holidays boost
        if date_entry['month'] == 2 and 15 <= date_entry['day'] <= 28:
            multiplier *= 2.5

        # Holiday boost
        if date_entry['is_holiday']:
            multiplier *= 2.5

        # Weekend boost
        if date_entry['is_weekend']:
            multiplier *= 2.0

        # Weather impact (1=perfect, 6=unsafe)
        weather_multipliers = {
            1: 1.6,   # Perfect - everyone skiing
            2: 1.4,   # Good - most people skiing
            3: 1.0,   # Fair - normal
            4: 0.5,   # Poor - half stay inside
            5: 0.2,   # Stormy - very few
            6: 0.05   # Unsafe - lifts may close
        }
        multiplier *= weather_multipliers.get(weather_cond_id, 1.0)

        # Time of day impact - peak hours have more riders
        hour = date_entry['hour']
        minute = date_entry['minute_quarter']

        # Morning peak (9:00-11:00) - highest usage
        if hour in [9, 10]:
            multiplier *= 2.0
        elif hour == 11:
            multiplier *= 1.8
        # Midday (11:30-13:30) - still busy
        elif hour in [12, 13]:
            multiplier *= 1.6
        # Early morning (8:30-9:00) - building up
        elif hour == 8 and minute >= 30:
            multiplier *= 0.8
        # Afternoon (14:00-15:30) - moderate
        elif hour in [14, 15]:
            multiplier *= 1.2
        # Late afternoon (16:00-16:30) - winding down
        elif hour == 16:
            multiplier *= 0.6

        return multiplier

    def _calculate_utilization(self, date_entry, weather_cond_id, volume_multiplier):
        """Calculate lift utilization percentage (0-100)."""
        # Base utilization
        base_util = 50

        # Higher utilization during busy times
        if volume_multiplier > 5.0:
            utilization = random.randint(85, 100)
        elif volume_multiplier > 3.0:
            utilization = random.randint(70, 90)
        elif volume_multiplier > 2.0:
            utilization = random.randint(55, 75)
        elif volume_multiplier > 1.0:
            utilization = random.randint(40, 60)
        else:
            utilization = random.randint(20, 45)

        # Ensure range is valid
        return max(10, min(100, utilization))

    def _calculate_duration(self, base_duration_minutes, utilization_pct):
        """
        Calculate total duration including queue time.
        Duration must be >= base duration (optimal ride time).
        Higher utilization = longer queues = longer total duration.
        """
        # Queue time increases with utilization
        if utilization_pct >= 90:
            queue_time = random.randint(8, 15)
        elif utilization_pct >= 75:
            queue_time = random.randint(4, 8)
        elif utilization_pct >= 60:
            queue_time = random.randint(2, 5)
        elif utilization_pct >= 40:
            queue_time = random.randint(0, 3)
        else:
            queue_time = 0

        total_duration = base_duration_minutes + queue_time

        # Ensure we never go below base duration
        return max(base_duration_minutes, total_duration)

    def _create_lift_slope_mapping(self, lifts, slopes):
        """
        Map lifts to slopes they serve.
        Lifts in the same ski area connect to slopes in that area.
        """
        lift_slope_map = {}

        # Group slopes by ski area
        slopes_by_area = {}
        for slope in slopes:
            area = slope['ski_area']
            if area not in slopes_by_area:
                slopes_by_area[area] = []
            slopes_by_area[area].append(slope['slope_id'])

        # Map each lift to slopes in its area
        for lift in lifts:
            area = lift['ski_area']
            connected_slopes = slopes_by_area.get(area, [1])
            lift_slope_map[lift['lift_id']] = connected_slopes

        return lift_slope_map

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

    def _load_lifts(self) -> List[Dict[str, Any]]:
        """Load lift dimension data from CSV.

        Returns:
            List of lift dictionaries

        Raises:
            MissingDependencyError: If dim_lift.csv is missing
        """
        csv_path = 'generated_data/dim_lift.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_lift first."
            )

        lifts = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                lifts.append({
                    'lift_id': int(row['lift_id']),
                    'lift_name': row['lift_name'],
                    'ski_area': row['ski_area'],
                    'duration_minutes': int(row['duration_minutes'])
                })
        return lifts

    def _load_slopes(self) -> List[Dict[str, Any]]:
        """Load slope dimension data from CSV.

        Returns:
            List of slope dictionaries

        Raises:
            MissingDependencyError: If dim_slope.csv is missing
        """
        csv_path = 'generated_data/dim_slope.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_slope first."
            )

        slopes = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                slopes.append({
                    'slope_id': int(row['slope_id']),
                    'ski_area': row['ski_area']
                })
        return slopes

    def _load_customer_segments(self) -> List[int]:
        """Load customer segment IDs from CSV.

        Returns:
            List of segment IDs

        Raises:
            MissingDependencyError: If dim_customer_segment.csv is missing
        """
        csv_path = 'generated_data/dim_customer_segment.csv'
        if not os.path.exists(csv_path):
            raise MissingDependencyError(
                f"Required file '{csv_path}' not found. Generate dim_customer_segment first."
            )

        segment_ids = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                segment_ids.append(int(row['segment_id']))
        return segment_ids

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
