# Ski Resort Data Warehouse Generator

A Python-based data warehouse generator for ski resort operations, demonstrating advanced Object-Oriented Programming (OOP), data structures, and algorithmic data generation.

**GitHub Repository**: https://github.com/drufinatscha/obereggen_data_generator.git

## � Quick Start

### Prerequisites
- Python 3.12+
- UV package manager (recommended) OR any Python environment with required packages

### Installation & Running

**Option 1: Using UV (Recommended)**
```bash
# Install dependencies
uv sync

# Run the generator
uv run main.py
```

**Option 2: Using existing Python environment**
```bash
# Install dependencies (if not already installed)
pip install faker requests

# Run the generator
python main.py
```

### Output
The script generates:
- `create_tables.sql` - DDL statements for all tables
- `generated_data/*.csv` - CSV files with synthetic data

## 📋 Project Overview

This project generates a complete star schema data warehouse for a ski resort, including realistic synthetic data for:
- **Ski pass sales** transactions
- **Lift operations** and customer movements
- **Snow making** operations and resource usage
- **Weather conditions** and their impact on operations

### Project Purpose

This data generator was specifically created to support a parallel Data Warehouse course project. The generated data was essential for completing the data warehouse implementation and analysis tasks required in that course. My group used the synthetic data produced by this generator to populate our data warehouse and perform comprehensive data analysis.

### Why CSV Files?

This project outputs data to CSV files rather than directly connecting to a database. This design decision was made because:

1. **Remote Database Deployment**: The data was intended for import into a remote database server, making local database connections unnecessary during development.

2. **Team Collaboration**: CSV files made it easy to share generated data with teammates for validation and review without requiring database access.

3. **Offline Development**: Working with CSV files eliminated the need for constant internet connectivity or VPN connections to update the remote database.

4. **Server Permission Constraints**: The remote database server had strict permissions - large SQL import scripts couldn't be executed directly. Only pgAdmin's import functionality was available, which works perfectly with CSV files.

5. **Flexibility**: CSV files can be easily imported into any database system (PostgreSQL, MySQL, etc.) or analyzed with other tools (Excel, pandas, etc.).

## 🏗️ Architecture

### Star Schema Design

```
Fact Tables:
├── fact_skipass_sales     → Sales transactions
├── fact_lift_operations   → Lift usage records
└── fact_snow_making       → Snow production operations

Shared Dimensions:
├── dim_date               → Temporal hierarchy (15-min granularity)
├── dim_customer           → Customer information  
├── dim_slope              → Ski slope details
├── dim_weather            → Weather measurements
└── dim_weather_condition  → Weather categories

Domain-Specific Dimensions:
├── Skipass:     dim_cash_desk, dim_skipass_type, dim_sales_channel
├── Lift Ops:    dim_lift, dim_customer_segment
└── Snow Making: dim_snow_machine, dim_energy_source, dim_water_source
```

### OOP Design

**Base Class with Template Method Pattern**
```python
SchemaComponent (Abstract Base)
    ├── create_table_sql()      # Common SQL generation
    ├── _build_insert_from_dict() # Data formatting
    └── generate_data()         # Abstract (must implement)
```

All tables inherit from `SchemaComponent`, ensuring consistent behavior while allowing specialized implementations.

**Model Classes** - Separate classes encapsulate business entities (`CustomerModel`, `DateModel`, `LiftModel`, etc.) with auto-incrementing IDs and validation logic.

## 🔧 Key Technical Features

### Data Generation Strategies

The project employs multiple data generation approaches, each tailored to specific dimension types:

#### 1. **Real-World Data (Static)**
Used for physical infrastructure that exists in reality:
- **Ski Lifts** (`dim_lift`): Hardcoded data for 18 actual lifts at Obereggen ski resort
- **Ski Slopes** (`dim_slope`): 41 real slopes with authentic names, difficulty levels, and locations
- **Cash Desks** (`dim_cash_desk`): Actual ticket sales locations at the resort

*Rationale*: These dimensions represent fixed physical assets that should match the real resort for authenticity.

#### 2. **External API Data**
Real-time weather data from Open-Meteo API:
- **Weather Integration** (`date_weather`): Fetches historical weather data for Obereggen's coordinates (46.367°N, 11.532°E) from November 2024 to April 2025
- **Data Caching**: API responses saved to `api_data/weather_api_data.csv` to avoid repeated API calls
- **Temporal Mapping**: Weather data mapped to hourly intervals, then applied to all 15-minute date records

*Rationale*: Real weather patterns ensure realistic correlations between conditions and ski resort operations.

#### 3. **Combinatorial Generation**
Systematic generation of all possible combinations:
- **Weather Conditions** (`dim_weather`): Creates 4,900 combinations from categorical ranges:
  - Temperature (7 ranges: extremely cold → warm)
  - Precipitation (7 types: no precipitation → heavy rain/snow)
  - Wind speed (4 categories: calm → storm)
  - Humidity (5 levels: very low → very high)
  - Sunshine (3 types: sunny, cloudy, foggy)
- **Weather Classification** (`dim_weather_condition`): 6 conditions (perfect, good, fair, poor, stormy, unsafe)

*Rationale*: Comprehensive coverage of all possible weather scenarios enables accurate condition classification for any weather data.

#### 4. **Synthetic Data with Faker Library**
Realistic fake data for customer information:
- **Customers** (`dim_customer`): Generates 1,000,000 customers using locale-specific Faker instances
  - **Localized names**: Italian, German, Austrian, Swiss, French names based on country distribution
  - **Age-based segmentation**: Weighted distribution across age groups (children, students, adults, seniors)
  - **Geographic diversity**: 40% Italy, 30% Germany, 15% Austria, 10% Switzerland, 5% France/Other

*Rationale*: Faker provides culturally appropriate names and demographics while maintaining statistical realism through weighted distributions.

#### 5. **Algorithm-Driven Fact Data**
Complex transactional data combining multiple dimensions:
- **Ski Pass Sales** (`fact_skipass_sales`): 
  - Combines customers, dates, pass types, cash desks, and weather
  - Seasonal patterns (peak vs off-season)
  - Weather-based pricing and demand adjustments
  - Time-of-day sales distributions (morning rush, midday peak)
  
- **Lift Operations** (`fact_lift_operations`):
  - Links customers, lifts, slopes, dates, and weather
  - Simulates realistic customer flow through the resort
  - Weather-dependent lift operations (closures during storms)
  - Capacity constraints and ride duration modeling
  
- **Snow Making** (`fact_snow_making`):
  - Combines snow machines, slopes, dates, weather, energy/water sources
  - Temperature-triggered operations (activates below 0°C)
  - Resource consumption calculations
  - Optimal production windows based on weather

*Rationale*: Fact tables require sophisticated algorithms to create realistic relationships between dimensions while maintaining business logic constraints (e.g., customers can't use lifts when weather is unsafe, snow machines only operate in cold weather).

### Realistic Data Generation Patterns
- **Seasonal variations**: Peak season vs off-season patterns
- **Holiday effects**: Christmas, New Year, February breaks
- **Time-of-day patterns**: Morning rush, midday peak, afternoon decline  
- **Weather dependency**: Sales and operations adapt to conditions

### Data Structures
- **Lists**: Collections of records, batching for performance
- **Dictionaries**: Row mappings, lookup tables
- **Custom Objects**: Type-safe models with encapsulated logic

### Safe Programming
- Type checking and validation
- Defensive programming with safe dictionary access
- Foreign key validation
- Error handling with custom exceptions

## 📂 Project Structure

```
project/
├── main.py                          # Entry point, orchestration
├── create_tables.sql                # Generated DDL statements
├── import_csv.sql                   # Data import scripts (reference)
│
├── generating_classes/              # Schema generators (OOP)
│   ├── schema_component.py          # Abstract base class
│   ├── column.py                    # Column metadata class
│   ├── date_weather.py              # Weather API integration
│   ├── shared_dims/                 # Shared dimensions
│   ├── skipass_sales/               # Skipass module
│   ├── lift_operations/             # Lift operations module
│   └── snow_making/                 # Snow making module
│
├── models/                          # Data models (business objects)
│   ├── shared/
│   ├── skipass_sales/
│   ├── lift_operations/
│   └── snow_making/
│
├── utils/
│   └── exceptions.py                # Custom exception classes
│
├── generated_data/                  # CSV output files
└── api_data/                        # External weather data
```

## 📊 Generated Data Volume

- **dim_date**: 17,378 records (15-min intervals, Nov 2024 - Apr 2025)
- **dim_customer**: 1,000,000 customers
- **fact_skipass_sales**: 1,152,055 transactions
- **fact_lift_operations**: 24,854,869 lift movements
- **fact_snow_making**: 949,866 snow production sessions

## 🎯 Alignment with Project Requirements

### ✅ Data Structures
Lists, dictionaries, custom objects, tuples/sets for efficient data handling

### ✅ Object-Oriented Programming  
Inheritance, polymorphism, encapsulation, composition, class-level state

### ✅ Algorithms
Temporal pattern generation, weighted random selection, seasonal adjustments, foreign key resolution

### ✅ I/O and Data Processing
CSV file generation, SQL script generation, weather API integration, batch processing

---

**Author**: Daniel Rufinatscha, created as part of Master's program at UNIBZ

This readme has been generated by AI to give the user an overview what the project looks like