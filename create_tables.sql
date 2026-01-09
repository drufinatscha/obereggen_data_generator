CREATE TABLE dim_customer_segment (
    segment_id INTEGER PRIMARY KEY NOT NULL, 
    pass_category VARCHAR NOT NULL, 
    age_group VARCHAR NOT NULL
);

CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY NOT NULL, 
    minute_quarter INTEGER NOT NULL, 
    hour INTEGER NOT NULL, 
    time_slot VARCHAR NOT NULL, 
    day INTEGER NOT NULL, 
    month INTEGER NOT NULL, 
    year INTEGER NOT NULL, 
    is_weekend BOOLEAN NOT NULL, 
    is_holiday BOOLEAN NOT NULL, 
    season_type VARCHAR NOT NULL
);

CREATE TABLE dim_customer (
    customer_id INTEGER PRIMARY KEY NOT NULL, 
    segment_id INTEGER NOT NULL REFERENCES dim_customer_segment(segment_id), 
    first_name VARCHAR NOT NULL, 
    last_name VARCHAR NOT NULL, 
    birth_date DATE NOT NULL, 
    customer_type VARCHAR NOT NULL, 
    country_of_origin VARCHAR
);

CREATE TABLE dim_weather_condition (
    weather_condition_id INTEGER PRIMARY KEY NOT NULL, 
    condition VARCHAR NOT NULL
);

CREATE TABLE dim_weather (
    weather_id INTEGER PRIMARY KEY NOT NULL, 
    temperature VARCHAR NOT NULL, 
    precipitation VARCHAR NOT NULL, 
    wind_speed VARCHAR NOT NULL, 
    humidity VARCHAR NOT NULL, 
    sunshine VARCHAR NOT NULL, 
    weather_condition_id INTEGER NOT NULL REFERENCES dim_weather_condition(weather_condition_id)
);

CREATE TABLE dim_slope (
    slope_id INTEGER PRIMARY KEY NOT NULL, 
    slope_name VARCHAR NOT NULL, 
    difficulty_level VARCHAR NOT NULL, 
    length VARCHAR NOT NULL, 
    ski_area VARCHAR NOT NULL
);

CREATE TABLE dim_lift (
    lift_id INTEGER PRIMARY KEY NOT NULL, 
    lift_name VARCHAR NOT NULL, 
    lift_type VARCHAR NOT NULL, 
    ski_area VARCHAR NOT NULL, 
    capacity_per_hour INTEGER NOT NULL, 
    duration_minutes INTEGER NOT NULL, 
    cost_per_ride FLOAT NOT NULL
);

CREATE TABLE fact_lift_operations (
    lift_operation_id INTEGER PRIMARY KEY NOT NULL, 
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id), 
    lift_id INTEGER NOT NULL REFERENCES dim_lift(lift_id), 
    weather_id INTEGER NOT NULL REFERENCES dim_weather(weather_id), 
    slope_id INTEGER NOT NULL REFERENCES dim_slope(slope_id), 
    segment_id INTEGER NOT NULL REFERENCES dim_customer_segment(segment_id), 
    total_duration_minutes INTEGER NOT NULL, 
    utilization_percentage INTEGER NOT NULL
);

CREATE TABLE dim_cash_desk (
    cash_desk_id INTEGER PRIMARY KEY NOT NULL, 
    cash_desk_name VARCHAR NOT NULL, 
    ski_area VARCHAR
);

CREATE TABLE dim_skipass_type (
    skipass_type_id INTEGER PRIMARY KEY NOT NULL, 
    pass_name VARCHAR NOT NULL, 
    duration_days INTEGER NOT NULL, 
    category VARCHAR NOT NULL
);

CREATE TABLE dim_sales_channel (
    sales_channel_id INTEGER PRIMARY KEY NOT NULL, 
    channel_name VARCHAR NOT NULL
);

CREATE TABLE fact_skipass_sales (
    sale_id INTEGER PRIMARY KEY NOT NULL, 
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id), 
    customer_id INTEGER NOT NULL REFERENCES dim_customer(customer_id), 
    cash_desk_id INTEGER NOT NULL REFERENCES dim_cash_desk(cash_desk_id), 
    skipass_type_id INTEGER NOT NULL REFERENCES dim_skipass_type(skipass_type_id), 
    sales_channel_id INTEGER NOT NULL REFERENCES dim_sales_channel(sales_channel_id), 
    weather_condition_id INTEGER NOT NULL REFERENCES dim_weather_condition(weather_condition_id), 
    total_revenue DECIMAL NOT NULL, 
    discount_percentage DECIMAL NOT NULL, 
    discount_amount DECIMAL NOT NULL, 
    price DECIMAL NOT NULL, 
    tickets_sold INTEGER NOT NULL
);

CREATE TABLE dim_energy_source (
    energy_source_id INTEGER PRIMARY KEY NOT NULL, 
    energy_source_name VARCHAR NOT NULL, 
    energy_type VARCHAR NOT NULL
);

CREATE TABLE dim_snow_machine (
    machine_id INTEGER PRIMARY KEY NOT NULL, 
    slope_id INTEGER NOT NULL REFERENCES dim_slope(slope_id), 
    manufacturer VARCHAR NOT NULL, 
    installation_year INTEGER NOT NULL, 
    model VARCHAR NOT NULL, 
    max_water_consumption_liters_per_hour DECIMAL NOT NULL, 
    max_energy_consumption_kwh_per_hour DECIMAL NOT NULL, 
    max_snow_production_m3_per_hour DECIMAL NOT NULL
);

CREATE TABLE dim_water_source (
    water_source_id INTEGER PRIMARY KEY NOT NULL, 
    water_source_name VARCHAR NOT NULL
);

CREATE TABLE fact_snow_making (
    snow_making_id INTEGER PRIMARY KEY NOT NULL, 
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id), 
    machine_id INTEGER NOT NULL REFERENCES dim_snow_machine(machine_id), 
    water_source_id INTEGER NOT NULL REFERENCES dim_water_source(water_source_id), 
    energy_source_id INTEGER NOT NULL REFERENCES dim_energy_source(energy_source_id), 
    weather_id INTEGER NOT NULL REFERENCES dim_weather(weather_id), 
    snow_produced_m3 DECIMAL NOT NULL, 
    volume_water_used_liters DECIMAL NOT NULL, 
    energy_consumed_kwh DECIMAL NOT NULL, 
    price_per_liter DECIMAL NOT NULL, 
    price_per_kwh DECIMAL NOT NULL, 
    total_water_cost DECIMAL NOT NULL, 
    total_energy_cost DECIMAL NOT NULL, 
    total_cost DECIMAL NOT NULL, 
    cost_per_m3_snow DECIMAL NOT NULL
);

