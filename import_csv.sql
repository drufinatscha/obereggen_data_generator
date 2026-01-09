-- INDEPENDENT DIMENSIONS (No Foreign Keys)
COPY dim_date (date_id, minute_quarter, hour, time_slot, day, month, year, is_weekend, is_holiday, season_type)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_date.csv' WITH (FORMAT csv, HEADER true);

COPY dim_weather_condition (weather_condition_id, condition)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_weather_condition.csv' WITH (FORMAT csv, HEADER true);

COPY dim_slope (slope_id, slope_name, difficulty_level, length, ski_area)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_slope.csv' WITH (FORMAT csv, HEADER true);

COPY dim_customer_segment (segment_id, pass_category, age_group)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_customer_segment.csv' WITH (FORMAT csv, HEADER true);

COPY dim_lift (lift_id, lift_name, lift_type, ski_area, capacity_per_hour, duration_minutes, cost_per_ride)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_lift.csv' WITH (FORMAT csv, HEADER true);

COPY dim_cash_desk (cash_desk_id, cash_desk_name, ski_area)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_cash_desk.csv' WITH (FORMAT csv, HEADER true);

COPY dim_sales_channel (sales_channel_id, channel_name)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_sales_channel.csv' WITH (FORMAT csv, HEADER true);

COPY dim_energy_source (energy_source_id, energy_source_name, energy_type)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_energy_source.csv' WITH (FORMAT csv, HEADER true);

COPY dim_water_source (water_source_id, water_source_name)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_water_source.csv' WITH (FORMAT csv, HEADER true);

COPY dim_skipass_type (skipass_type_id, pass_name, duration_days, category)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_skipass_type.csv' WITH (FORMAT csv, HEADER true);

-- DEPENDENT DIMENSIONS (With Foreign Keys)
COPY dim_customer (customer_id, segment_id, first_name, last_name, birth_date, customer_type, country_of_origin)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_customer.csv' WITH (FORMAT csv, HEADER true);

COPY dim_weather (weather_id, temperature, precipitation, wind_speed, humidity, sunshine, weather_condition_id)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_weather.csv' WITH (FORMAT csv, HEADER true);

COPY dim_snow_machine (machine_id, slope_id, manufacturer, installation_year, model, max_water_consumption_liters_per_hour, max_energy_consumption_kwh_per_hour, max_snow_production_m3_per_hour)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\dim_snow_machine.csv' WITH (FORMAT csv, HEADER true);

-- FACT TABLES
COPY fact_lift_operations (lift_operation_id, date_id, lift_id, weather_id, slope_id, segment_id, total_duration_minutes, utilization_percentage)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\fact_lift_operations.csv' WITH (FORMAT csv, HEADER true);

COPY fact_skipass_sales (sale_id, date_id, customer_id, cash_desk_id, skipass_type_id, sales_channel_id, weather_condition_id, total_revenue, discount_percentage, discount_amount, price, tickets_sold)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\fact_skipass_sales.csv' WITH (FORMAT csv, HEADER true);

COPY fact_snow_making (snow_making_id, date_id, machine_id, water_source_id, energy_source_id, weather_id, snow_produced_m3, volume_water_used_liters, energy_consumed_kwh, price_per_liter, price_per_kwh, total_water_cost, total_energy_cost, total_cost, cost_per_m3_snow)
FROM 'C:\Users\danie\Documents\Uni\master_unibz\1_semester\programming_in_python\project\generated_data\fact_snow_making.csv' WITH (FORMAT csv, HEADER true);