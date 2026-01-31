# Shared dimensions
from generating_classes.date_weather import DateWeather
from generating_classes.shared_dims.dim_customer import DimCustomer
from generating_classes.shared_dims.dim_date import DimDate
from generating_classes.shared_dims.dim_slope import DimSlope
from generating_classes.shared_dims.dim_weather import DimWeather
from generating_classes.shared_dims.dim_weather_condition import DimWeatherCondition

# Lift operations
from generating_classes.lift_operations.fact_lift_operations import FactLiftOperations
from generating_classes.lift_operations.dim_customer_segment import DimCustomerSegment
from generating_classes.lift_operations.dim_lift import DimLift

# Skipass sales
from generating_classes.skipass_sales.fact_skipass_sales import FactSkipassSales
from generating_classes.skipass_sales.dim_cash_desk import DimCashDesk
from generating_classes.skipass_sales.dim_pass_type import DimSkipassType
from generating_classes.skipass_sales.dim_sales_channel import DimSalesChannel

# Snow making
from generating_classes.snow_making.fact_snow_making import FactSnowMaking
from generating_classes.snow_making.dim_energy_source import DimEnergySource
from generating_classes.snow_making.dim_snow_machine import DimSnowMachine
from generating_classes.snow_making.dim_water_source import DimWaterSource

# Custom exceptions
from utils.exceptions import MissingDependencyError, InvalidDataError, DataGenerationError


def generate_all_objects():
    """
    Create all table generator objects in dependency order.

    Order:
    1. Independent dimensions (no CSV dependencies)
    2. date_weather (depends on dim_date and dim_weather)
    3. Fact tables (depend on dimensions and date_weather)

    Returns:
        List of table objects in correct generation order
    """
    list_of_objects = []

    # ========================================
    # PHASE 1: Independent Dimensions
    # ========================================
    print("Phase 1: Independent dimension tables")

    # Shared dimensions (no dependencies)
    dim_date = DimDate()
    dim_weather_condition = DimWeatherCondition()
    dim_weather = DimWeather()
    dim_slope = DimSlope()
    dim_customer_segment = DimCustomerSegment()
    dim_customer = DimCustomer()

    # Lift operations dimensions
    dim_lift = DimLift()

    # Skipass sales dimensions
    dim_cash_desk = DimCashDesk()
    dim_skipass_type = DimSkipassType()
    dim_sales_channel = DimSalesChannel()

    # Snow making dimensions
    dim_energy_source = DimEnergySource()
    dim_water_source = DimWaterSource()
    dim_snow_machine = DimSnowMachine()

    list_of_objects.extend([
        dim_date,
        dim_weather_condition,
        dim_weather,
        dim_slope,
        dim_customer_segment,
        dim_customer,
        dim_lift,
        dim_cash_desk,
        dim_skipass_type,
        dim_sales_channel,
        dim_energy_source,
        dim_water_source,
        dim_snow_machine
    ])

    # ========================================
    # PHASE 2: Bridge Table
    # ========================================
    print("Phase 2: Bridge table (date_weather)")

    # Requires: dim_date, dim_weather
    date_weather = DateWeather()
    list_of_objects.append(date_weather)

    # ========================================
    # PHASE 3: Fact Tables
    # ========================================
    print("Phase 3: Fact tables")

    # Requires: dim_date, dim_customer, dim_cash_desk, dim_skipass_type, dim_sales_channel, date_weather
    fact_skipass_sales = FactSkipassSales()

    # Requires: dim_date, dim_lift, dim_slope, dim_customer_segment, date_weather
    fact_lift_operations = FactLiftOperations()

    # Requires: dim_date, dim_snow_machine, dim_water_source, dim_energy_source, date_weather, dim_weather
    fact_snow_making = FactSnowMaking()

    list_of_objects.extend([
        fact_skipass_sales,
        fact_lift_operations,
        fact_snow_making
    ])

    return list_of_objects


def generate_base_tables(objects_list):
    """
    Generate SQL statements for all tables and save to a file.
    Args:
        objects_list: List of table generator objects
    """

    # Generate SQL statements and save to file
    with open('create_tables.sql', 'w') as f:
        for table in objects_list:
            sql = table.create_table_sql()
            f.write(sql + '\n\n')

    print("\n✓ All SQL statements have been saved to 'create_tables.sql'")


def generate_data_files(objects_list):
    """
    Generate data files for all tables with proper exception handling.

    Args:
        objects_list: List of table generator objects
    """
    success_count = 0
    failed_count = 0

    for table in objects_list:
        table_name = table.table_name
        try:
            print(f"\n{'='*60}")
            print(f"Generating: {table_name}")
            print('='*60)

            result = table.generate_data()
            print(f"✓ {result}")
            success_count += 1

        except MissingDependencyError as e:
            print(f"✗ DEPENDENCY ERROR in {table_name}:")
            print(f"  {str(e)}")
            print(f"  Please generate the required dependencies first.")
            failed_count += 1

        except InvalidDataError as e:
            print(f"✗ DATA ERROR in {table_name}:")
            print(f"  {str(e)}")
            print(f"  The data file may be corrupted or invalid.")
            failed_count += 1

        except ValueError as e:
            print(f"✗ VALIDATION ERROR in {table_name}:")
            print(f"  {str(e)}")
            print(f"  Check the input data for invalid values.")
            failed_count += 1

        except Exception as e:
            print(f"✗ UNEXPECTED ERROR in {table_name}:")
            print(f"  {type(e).__name__}: {str(e)}")
            failed_count += 1

    # Print summary
    print(f"\n{'='*60}")
    print("GENERATION SUMMARY")
    print('='*60)
    print(f"✓ Successful: {success_count}/{len(objects_list)}")
    print(f"✗ Failed: {failed_count}/{len(objects_list)}")

    if failed_count > 0:
        print("\nNote: Some tables failed to generate.")
        print("Check the errors above and ensure dependencies are generated first.")
    else:
        print("\n🎉 All data files generated successfully!")


if __name__ == "__main__":

    # to generate all tables and create all csv data files
    all_objects = generate_all_objects()
    generate_base_tables(all_objects)
    generate_data_files(all_objects)

    # to just generate single tables, create the object first and then call the wanted methods:
    # dim_customer = DimCustomer()
    # print(dim_customer.create_table_sql())
    # dim_customer.generate_data()
