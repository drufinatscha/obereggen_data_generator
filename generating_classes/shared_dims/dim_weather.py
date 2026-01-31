import csv
import os
from generating_classes.column import Column
from generating_classes.schema_component import SchemaComponent
from models.shared.weather_model import WeatherModel


class DimWeather(SchemaComponent):
    def __init__(self):
        name = "dim_weather"
        columns = [
            Column("weather_id", "INTEGER", "PRIMARY KEY NOT NULL"),
            Column("temperature", "VARCHAR", "NOT NULL"),
            Column("precipitation", "VARCHAR", "NOT NULL"),
            Column("wind_speed", "VARCHAR", "NOT NULL"),
            Column("humidity", "VARCHAR", "NOT NULL"),
            Column("sunshine", "VARCHAR", "NOT NULL"),
            Column("weather_condition_id", "INTEGER",
                   "NOT NULL REFERENCES dim_weather_condition(weather_condition_id)"),
        ]
        super().__init__(name, columns)
        self.weathers = []

    def generate_data(self) -> str:
        """
        Generate SQL INSERT statements for all combinations of weather metrics.
        For ski resorts: cold is good, moderate snow is ideal, low wind is preferred.
        """
        # Clear previous data and reset counter
        self.weathers = []
        WeatherModel._id_counter = 1

        # Temperature ranges
        # Cold temperatures are ideal for skiing
        temperature_ranges = [
            "extremely cold",      # < -15°C - excellent for snow preservation
            "very cold",           # -15°C to -8°C - ideal skiing conditions
            "cold",                # -8°C to 0°C - good skiing conditions
            "cool",                # 0°C to 5°C - acceptable, snow may soften
            "mild",                # 5°C to 10°C - marginal, snow degradation
            "rather warm",         # 10°C to 15°C - poor for skiing
            "warm"                 # > 15°C - very poor, snow melting
        ]

        # Precipitation ranges
        # Moderate snow is ideal, heavy snow can close lifts, rain is bad
        precipitation_ranges = [
            "no precipitation",    # Clear conditions
            "light snow",          # Ideal - fresh powder
            "moderate snow",       # Good - accumulating snow
            "heavy snow",          # Challenging - may affect visibility/operations
            "light rain",          # Poor - damages snow quality
            "moderate rain",       # Very poor - significant snow damage
            "heavy rain"           # Severe - operations impacted
        ]

        # Wind speed ranges
        # Low wind is ideal, high wind closes lifts
        wind_speed_ranges = [
            "calm",                # 0-15 km/h - ideal conditions
            "moderate wind",       # 15-40 km/h - acceptable
            "strong wind",         # 40-70 km/h - many lifts may close
            "storm"                # > 70 km/h - resort closure likely
        ]

        # Humidity ranges
        humidity_ranges = [
            "very low",            # < 30% - dry air
            "low",                 # 30-45% - comfortable
            "moderate",            # 45-60% - normal
            "high",                # 60-75% - humid
            "very high"            # > 75% - very humid
        ]

        # Sunshine type ranges
        sunshine_ranges = [
            "sunny",               # Clear to mostly sunny - good visibility
            "cloudy",              # Cloudy to overcast - limited visibility
            "foggy"                # Poor visibility - dangerous
        ]

        # Generate all combinations and create model objects
        for temp in temperature_ranges:
            for precip in precipitation_ranges:
                for wind in wind_speed_ranges:
                    for humidity in humidity_ranges:
                        for sunshine in sunshine_ranges:
                            # Create weather model object (without condition_id)
                            weather_obj = WeatherModel(
                                temp, precip, wind, humidity, sunshine)
                            self.weathers.append(weather_obj)

        # Write CSV file
        os.makedirs('generated_data', exist_ok=True)
        csv_filename = f"generated_data/{self.table_name}.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            # Get column names from the columns definition
            fieldnames = [col.name for col in self.columns]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            # Write header
            writer.writeheader()

            # Write data rows - calculate condition_id here
            for weather_obj in self.weathers:
                row_data = weather_obj.__dict__.copy()
                # Calculate condition_id based on weather parameters
                row_data['weather_condition_id'] = self._calculate_weather_condition(
                    weather_obj.temperature,
                    weather_obj.precipitation,
                    weather_obj.wind_speed,
                    weather_obj.humidity,
                    weather_obj.sunshine
                )
                writer.writerow(row_data)

        return f"CSV file '{csv_filename}' created successfully with {len(self.weathers)} rows."

    def _calculate_weather_condition(self, temp, precip, wind, humidity, sunshine):
        """
        Calculate weather condition ID based on ski resort criteria.
        Returns: 1=perfect, 2=good, 3=fair, 4=poor, 5=stormy, 6=unsafe
        """
        score = 0

        # Temperature scoring (cold is good for ski resorts)
        temp_scores = {
            "extremely cold": 10,
            "very cold": 10,
            "cold": 9,
            "cool": 6,
            "mild": 3,
            "rather warm": 1,
            "warm": 0
        }
        score += temp_scores.get(temp, 5)

        # Precipitation scoring (light/moderate snow is ideal, rain is bad)
        precip_scores = {
            "no precipitation": 8,
            "light snow": 10,
            "moderate snow": 9,
            "heavy snow": 5,
            "light rain": 2,
            "moderate rain": 0,
            "heavy rain": -2
        }
        score += precip_scores.get(precip, 5)

        # Wind speed scoring (calm is best, storm is dangerous)
        wind_scores = {
            "calm": 10,
            "moderate wind": 6,
            "strong wind": 2,
            "storm": -5
        }
        score += wind_scores.get(wind, 5)

        # Humidity has minimal impact on condition classification
        humidity_scores = {
            "very low": 5,
            "low": 5,
            "moderate": 5,
            "high": 4,
            "very high": 3
        }
        score += humidity_scores.get(humidity, 5)

        # Sunshine scoring (sunny is ideal, fog is dangerous)
        sunshine_scores = {
            "sunny": 8,
            "cloudy": 4,
            "foggy": -3
        }
        score += sunshine_scores.get(sunshine, 5)

        # Convert total score to condition ID
        # Unsafe conditions first (fog is particularly dangerous for skiing)
        # if wind == "storm":
        #     return 6

        # Storm conditions (strong wind with bad weather)
        # if (wind == "strong wind" and precip in ["heavy snow", "moderate rain", "heavy rain"]):
        #     return 5

        # Unsafe conditions (extreme weather combinations)
        if score < 17:
            return 6

        if score < 22:
            return 5

        # Poor conditions
        if score < 25 or precip == "light rain" or wind == "strong wind":
            return 4

        # Fair conditions
        if score < 28:
            return 3

        # Good conditions
        if score < 35:
            return 2

        # Perfect conditions
        return 1
