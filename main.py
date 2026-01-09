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


def generate_all_objects():
    list_of_objects = []

    dim_customer_segment = DimCustomerSegment()
    list_of_objects.append(dim_customer_segment)

    # Shared dimensions
    dim_date = DimDate()
    dim_customer = DimCustomer()
    dim_weather_condition = DimWeatherCondition()
    dim_weather = DimWeather()
    dim_slope = DimSlope()
    list_of_objects.extend(
        [dim_date, dim_customer, dim_weather_condition, dim_weather, dim_slope])

    # Lift operations

    dim_lift = DimLift()
    fact_lift_operations = FactLiftOperations()
    list_of_objects.extend(
        [dim_lift, fact_lift_operations])

    # Skipass sales
    dim_cash_desk = DimCashDesk()
    dim_skipass_type = DimSkipassType()
    dim_sales_channel = DimSalesChannel()
    fact_skipass_sales = FactSkipassSales()
    list_of_objects.extend(
        [dim_cash_desk, dim_skipass_type, dim_sales_channel, fact_skipass_sales])

    # Snow making
    dim_energy_source = DimEnergySource()
    dim_snow_machine = DimSnowMachine()
    dim_water_source = DimWaterSource()
    fact_snow_making = FactSnowMaking()
    list_of_objects.extend(
        [dim_energy_source, dim_snow_machine, dim_water_source, fact_snow_making])

    return list_of_objects


def generate_base_tables(objects_list):

    # # Instantiate all classes
    # # Shared dimensions
    # dim_date = DimDate()
    # dim_customer = DimCustomer()
    # dim_weather_condition = DimWeatherCondition()
    # dim_weather = DimWeather()
    # dim_slope = DimSlope()

    # # Lift operations
    # fact_lift_operations = FactLiftOperations()
    # dim_customer_segment = DimCustomerSegment()
    # dim_lift = DimLift()

    # # Skipass sales
    # fact_skipass_sales = FactSkipassSales()
    # dim_cash_desk = DimCashDesk()
    # dim_pass_type = DimPassType()
    # dim_sales_channel = DimSalesChannel()

    # # Snow making
    # fact_snow_making = FactSnowMaking()
    # dim_energy_source = DimEnergySource()
    # dim_snow_machine = DimSnowMachine()
    # dim_water_source = DimWaterSource()

    # # Collect all tables - dimensions first, then fact tables with foreign keys
    # all_tables = [
    #     # dimenstion tables without foreign keys
    #     dim_slope,
    #     dim_customer_segment,
    #     dim_lift,
    #     dim_energy_source,
    #     dim_water_source,
    #     dim_cash_desk,
    #     dim_pass_type,
    #     dim_sales_channel,
    #     dim_date,
    #     dim_weather_condition,
    #     # dimensions with foreign keys
    #     dim_snow_machine,
    #     dim_customer,
    #     dim_weather,

    #     # Fact tables (with foreign keys) - must be created last
    #     fact_lift_operations,
    #     fact_skipass_sales,
    #     fact_snow_making
    # ]

    # Generate SQL statements and save to file
    with open('create_tables.sql', 'w') as f:
        for table in objects_list:
            sql = table.create_table_sql()
            f.write(sql + '\n\n')
            print(sql)

    print("\n✓ All SQL statements have been saved to 'create_tables.sql'")


def generate_data_files(objects_list):
    for table in objects_list:
        result = table.generate_data()
        print(result)


if __name__ == "__main__":

    dim_snow_machine = DimSnowMachine()
    dim_snow_machine.generate_data()

    # all_objects = generate_all_objects()
    # generate_base_tables(all_objects)
    # generate_data_files(all_objects)
    # # customer_segment = DimCustomerSegment()
    # # print(customer_segment.generate_data())

    # # customer = DimCustomer()
    # # print(customer.generate_data(22000))

    # date = DimDate()
    # date.generate_data()

    # weather_condition = DimWeatherCondition()
    # weather_condition.generate_data()

    # weather = DimWeather()
    # weather.generate_data()

    # date_weather = DateWeather()
    # date_weather.generate_data()
