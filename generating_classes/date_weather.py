from typing import Dict, List, Any, Optional, Tuple
import csv
import os
import requests
from datetime import datetime
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from utils.exceptions import MissingDependencyError


class DateWeather(SchemaComponent):
    # Coordinates for Obereggen ski resort
    LAT = 46.367226
    LON = 11.531779
    START_DATE = "2024-11-01"
    END_DATE = "2025-04-30"

    def __init__(self):
        name = "date_weather"
        columns = [
            Column("date_id", "INTEGER",
                   "PRIMARY KEY NOT NULL REFERENCES dim_date(date_id)"),
            Column("weather_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather(weather_id)"),
            Column("weather_condition_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather_condition(weather_condition_id)"),
        ]
        super().__init__(name, columns)
        self.date_weather_records = []
        self.weather_by_params = {}

    def _fetch_real_weather_data(self) -> Dict[str, List[Any]]:
        """
        Fetch real weather data from Open-Meteo API for Obereggen ski resort.
        Returns hourly weather data.
        """
        url = (f"https://archive-api.open-meteo.com/v1/archive?"
               f"latitude={self.LAT}&longitude={self.LON}"
               f"&start_date={self.START_DATE}&end_date={self.END_DATE}"
               f"&hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,cloud_cover"
               f"&timezone=Europe/Rome")

        print(f"Fetching real weather data from Open-Meteo API...")
        print(f"Location: Obereggen ({self.LAT}, {self.LON})")
        print(f"Date range: {self.START_DATE} to {self.END_DATE}")

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            print(f"✓ Successfully fetched weather data")
            return data['hourly']
        except requests.exceptions.RequestException as e:
            raise Exception(
                f"Failed to fetch weather data from Open-Meteo API: {e}")

    def _save_api_data_to_csv(self, weather_data: Dict[str, List[Any]], date_id_map: Dict[Tuple[int, int, int, int], List[int]]) -> None:
        """
        Save API weather data to CSV file for reuse.

        Args:
            weather_data: Raw hourly weather data from API
            date_id_map: Dictionary mapping (year, month, day, hour) to list of date_ids
        """
        os.makedirs('api_data', exist_ok=True)
        csv_filename = "api_data/weather_api_data.csv"

        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['date_id', 'datetime', 'temperature_2m',
                          'relative_humidity_2m', 'precipitation',
                          'wind_speed_10m', 'cloud_cover']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for i, timestamp in enumerate(weather_data['time']):
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                hour_key = (dt.year, dt.month, dt.day, dt.hour)

                # Get the first date_id for this hour (all 15-min intervals share same weather)
                date_ids = date_id_map.get(hour_key, [])
                if date_ids:
                    # Use first 15-min interval's date_id
                    date_id = date_ids[0]
                else:
                    continue  # Skip if no matching date_id

                # Format datetime as yyyy-mm-dd hh:mm
                datetime_str = dt.strftime('%Y-%m-%d %H:%M')

                writer.writerow({
                    'date_id': date_id,
                    'datetime': datetime_str,
                    'temperature_2m': weather_data['temperature_2m'][i],
                    'relative_humidity_2m': weather_data['relative_humidity_2m'][i],
                    'precipitation': weather_data['precipitation'][i],
                    'wind_speed_10m': weather_data['wind_speed_10m'][i],
                    'cloud_cover': weather_data['cloud_cover'][i]
                })

        print(f"✓ API data saved to {csv_filename}")

    def _load_api_data_from_csv(self) -> Optional[Dict[str, List[Any]]]:
        """
        Load weather data from previously saved CSV file.
        Returns data in the same format as _fetch_real_weather_data().
        """
        csv_filename = "api_data/weather_api_data.csv"

        if not os.path.exists(csv_filename):
            return None

        print(f"Loading weather data from {csv_filename}...")

        # Reconstruct the hourly data structure
        weather_data = {
            'time': [],
            'temperature_2m': [],
            'relative_humidity_2m': [],
            'precipitation': [],
            'wind_speed_10m': [],
            'cloud_cover': []
        }

        with open(csv_filename, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Parse datetime string back to ISO format
                dt = datetime.strptime(row['datetime'], '%Y-%m-%d %H:%M')
                weather_data['time'].append(dt.isoformat())
                weather_data['temperature_2m'].append(
                    float(row['temperature_2m']) if row['temperature_2m'] else None)
                weather_data['relative_humidity_2m'].append(
                    float(row['relative_humidity_2m']) if row['relative_humidity_2m'] else None)
                weather_data['precipitation'].append(
                    float(row['precipitation']) if row['precipitation'] else 0.0)
                weather_data['wind_speed_10m'].append(
                    float(row['wind_speed_10m']) if row['wind_speed_10m'] else None)
                weather_data['cloud_cover'].append(
                    float(row['cloud_cover']) if row['cloud_cover'] else None)

        print(
            f"✓ Loaded {len(weather_data['time'])} hourly weather records from cache")
        return weather_data

    def _map_temperature(self, temp_celsius: float) -> str:
        """Map temperature in Celsius to categorical ranges."""
        if temp_celsius < -15:
            return "extremely cold"
        elif temp_celsius < -8:
            return "very cold"
        elif temp_celsius < 0:
            return "cold"
        elif temp_celsius < 5:
            return "cool"
        elif temp_celsius < 10:
            return "mild"
        elif temp_celsius < 15:
            return "rather warm"
        else:
            return "warm"

    def _map_precipitation(self, precip_mm: float, temp_celsius: float) -> str:
        """Map precipitation in mm to categorical ranges, considering temperature for snow/rain."""
        if precip_mm == 0:
            return "no precipitation"

        # Determine if it's snow or rain based on temperature
        is_snow = temp_celsius <= 2

        if is_snow:
            if precip_mm < 2:
                return "light snow"
            elif precip_mm < 10:
                return "moderate snow"
            else:
                return "heavy snow"
        else:
            if precip_mm < 2:
                return "light rain"
            elif precip_mm < 10:
                return "moderate rain"
            else:
                return "heavy rain"

    def _map_wind_speed(self, wind_kmh: float) -> str:
        """Map wind speed in km/h to categorical ranges."""
        if wind_kmh < 15:
            return "calm"
        elif wind_kmh < 40:
            return "moderate wind"
        elif wind_kmh < 70:
            return "strong wind"
        else:
            return "storm"

    def _map_humidity(self, humidity_percent: float) -> str:
        """Map humidity percentage to categorical ranges."""
        if humidity_percent < 30:
            return "very low"
        elif humidity_percent < 45:
            return "low"
        elif humidity_percent < 60:
            return "moderate"
        elif humidity_percent < 75:
            return "high"
        else:
            return "very high"

    def _map_sunshine(self, cloud_cover_percent: float) -> str:
        """Map cloud cover percentage to sunshine categories."""
        if cloud_cover_percent < 20:
            return "sunny"
        elif cloud_cover_percent < 80:
            return "cloudy"
        else:
            return "foggy"

    def _load_weather_patterns(self) -> None:
        """
        Load all weather combinations from CSV and index them by their parameters.
        Stores both weather_id and condition_id from dim_weather.csv.

        Raises:
            MissingDependencyError: If dim_weather.csv is missing
        """
        weather_csv = "generated_data/dim_weather.csv"
        if not os.path.exists(weather_csv):
            raise MissingDependencyError(
                f"Required file '{weather_csv}' not found. Generate dim_weather first.")

        with open(weather_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                weather_id = int(row['weather_id'])
                condition_id = int(row['weather_condition_id'])
                temp = row['temperature']
                precip = row['precipitation']
                wind = row['wind_speed']
                humidity = row['humidity']
                sunshine = row['sunshine']

                # Index by all parameters (store both weather_id and condition_id)
                key = (temp, precip, wind, humidity, sunshine)
                self.weather_by_params[key] = {
                    'weather_id': weather_id,
                    'condition_id': condition_id
                }

    def _get_weather_id_from_params(self, params: Tuple[str, str, str, str, str]) -> Dict[str, int]:
        """Returns a dictionary containing weather_id and the CSV's condition_id."""
        if params in self.weather_by_params:
            return self.weather_by_params[params]

        # Fallback if the specific combination from the API isn't in your CSV
        print(f"Warning: Weather combination not found: {params}")
        return {'weather_id': 1, 'condition_id': 1}

    def generate_data(self) -> str:
        """
        Generate weather assignments using real weather data from Open-Meteo API.
        Maps each date_id to real weather conditions.
        Uses cached API data if available, otherwise fetches from API.

        Returns:
            str: Success message with record count

        Raises:
            MissingDependencyError: If required dependency files are missing
        """
        # Load weather patterns first
        self._load_weather_patterns()

        # Load dates from CSV
        date_csv = "generated_data/dim_date.csv"
        if not os.path.exists(date_csv):
            raise MissingDependencyError(
                f"Required file '{date_csv}' not found. Generate dim_date first.")

        dates = []
        date_id_map = {}  # Map (year, month, day, hour) -> [date_ids]

        with open(date_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_entry = {
                    'date_id': int(row['date_id']),
                    'year': int(row['year']),
                    'month': int(row['month']),
                    'day': int(row['day']),
                    'hour': int(row['hour']),
                    'minute_quarter': int(row['minute_quarter'])
                }
                dates.append(date_entry)

                # Build hour key mapping for API data caching
                hour_key = (date_entry['year'], date_entry['month'],
                            date_entry['day'], date_entry['hour'])
                if hour_key not in date_id_map:
                    date_id_map[hour_key] = []
                date_id_map[hour_key].append(date_entry['date_id'])

        # Try to load from cache first, otherwise fetch from API
        weather_data = self._load_api_data_from_csv()

        if weather_data is None:
            # Fetch from API and save to cache
            weather_data = self._fetch_real_weather_data()
            self._save_api_data_to_csv(weather_data, date_id_map)

        # Sort dates to ensure chronological order
        dates.sort(key=lambda x: (
            x['year'], x['month'], x['day'], x['hour'], x['minute_quarter']))

        # Create lookup for weather data by hour
        weather_by_hour = {}
        for i, timestamp in enumerate(weather_data['time']):
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            key = (dt.year, dt.month, dt.day, dt.hour)
            weather_by_hour[key] = {
                'temp': weather_data['temperature_2m'][i],
                'humidity': weather_data['relative_humidity_2m'][i],
                'precip': weather_data['precipitation'][i],
                'wind': weather_data['wind_speed_10m'][i],
                'cloud_cover': weather_data['cloud_cover'][i]
            }

        print(
            f"Processing {len(dates)} date entries with real weather data...")

        # Generate weather assignments
        self.date_weather_records = []
        missing_count = 0

        for date_entry in dates:
            # Get weather data for this hour (same for all 15-min intervals)
            hour_key = (date_entry['year'], date_entry['month'],
                        date_entry['day'], date_entry['hour'])

            if hour_key not in weather_by_hour:
                missing_count += 1
                # Use default weather if data is missing
                params = ("cold", "no precipitation",
                          "calm", "moderate", "sunny")
            else:
                hourly_weather = weather_by_hour[hour_key]

                # Map API values to categorical ranges
                temp = self._map_temperature(hourly_weather['temp'])
                precip = self._map_precipitation(
                    hourly_weather['precip'], hourly_weather['temp'])
                wind = self._map_wind_speed(hourly_weather['wind'])
                humidity = self._map_humidity(hourly_weather['humidity'])
                sunshine = self._map_sunshine(hourly_weather['cloud_cover'])

                params = (temp, precip, wind, humidity, sunshine)

            # Get weather_id and condition_id from dim_weather.csv
            weather_info = self._get_weather_id_from_params(params)

            # Create record using the weather_condition_id from dim_weather.csv
            # This ensures consistency between date_weather and dim_weather
            self.date_weather_records.append({
                'date_id': date_entry['date_id'],
                'weather_id': weather_info['weather_id'],
                'weather_condition_id': weather_info['condition_id']
            })

        if missing_count > 0:
            print(
                f"Warning: {missing_count} date entries had missing weather data")

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for record in self.date_weather_records:
                writer.writerow(record)

        return f"CSV file '{csv_filename}' created successfully with {len(self.date_weather_records)} rows using real weather data."
