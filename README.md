# Description

A Python-based data pipeline that fetches, processes, and integrates construction information from Europe and USA from external APIs.

This project was developed for a professional portfolio to demonstrate clean code principles, scheduling, and structured data transformation.

## Construction-Market ETL Pipeline

This pipeline one time per month extract and merge data from public APIs:
* **Eurostat API** (https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data): Provides about construction information in Europe such as changing in the market prices of residential properties over time and the future trend of construction activity based on approved projects.

* **FRED API** (https://api.stlouisfed.org/fred): Provides about construction information in USA such as the average change over time in the selling prices received by domestic producers for materials used in construction. and the number of new residential construction projects that have broken ground during the month.

* **Yahoo Finance Tickers**: These tickers track major Exchange-Traded Funds (ETFs) that represent the performance of the U.S. homebuilding and residential construction sectors.

* **Open-Meteo API** (https://archive-api.open-meteo.com/v1/archive): displays archive weather metrics such as: city, date, max_temperature, min_temperature, precipitation for Warsaw, Berlin, Madrid, Helsinki and Paris.


## Technologies

- Python
- PostgreSQL
- SQLAlchemy
- requests
- Pandas
- yfinance
- python-dotenv
- schedule
- Docker
- Docker Compose

## How to run

**Local:**
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Create `.env` file (see Environment Variables below)
4. Run: `python main.py`

**Docker:**
1. Clone the repository
2. Create `.env` file (see Environment Variables below)
3. Run: `docker-compose up --build`

## Project structure

```
construction-market-pipeline
│
├── images/
│   ├── european_union_housing_market.JPG
│   ├── us_construction_market.JPG
│   └── weather_construction_seasonality.JPG
│
├── sql/
│   └── create_tables.sql
│
├── src/
│   ├── extracts/
│   │   ├── __init__.py
│   │   ├── extract_eurostat.py
│   │   ├── extract_FRED.py
│   │   ├── extract_Open_Meteo.py
│   │   └── extract_Yahoo_Finance.py
│   │
│   ├── transforms/
│   │   ├── __init__.py
│   │   ├── transform_eurostat.py
│   │   ├── transform_FRED.py
│   │   ├── transform_Open_Meteo.py
│   │   └── transform_Yahoo_Finance.py
│   │
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   └── load.py
│
├── .env
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── main.py
├── README.md
└── requirements.txt
```


## Environment Variables

Create a `.env` file in the root directory:

FRED_API = your_fred_api
DB_USER=your_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_db

## Database Schema

The staging layer serves as a data preservation checkpoint that enables seamless reprocessing in the event of issues within fact tables, which themselves guarantee that only the required data structures are delivered rather than an unfiltered dataset.

Dimension tables optimize query performance by replacing repetitive textual data, such as country names or dates, with numeric keys that accelerate processing and simplify the integration of multiple tables into a unified star schema.

This architecture streamlines data modeling and ensures an intuitive, structured layout for building reports and performing analysis within business intelligence tools like Power BI.

There are 5 tables in staging layer in this pipeline: stg_eurostat_hpi, stg_eurostat_permits, stg_fred_construction, stg_yahoo_etf, stg_weather where data settles after ingestion. For analytical were built dim_tables: dim_country and dim_date and fact_tables: fact_house_prices, fact_building_permits, fact_us_construction, fact_market_sentiment.

## Dashboard

### European Union Housing Market

![European Union Housing Market Dashboard](images/european_union_housing_market.jpg)

### US Construction Market

![US Construction Market Dashboard](images/us_construction_market.jpg)

### Weather & Construction Seasonality

![Weather & Construction Seasonality Dashboard](images/weather_construction_seasonality.jpg)

Note: the chart above shows a correlation between temperature and permit issuance, not a direct causal relationship — permits are typically granted before construction physically begins, so this visualization reflects an indirect seasonal pattern rather than real-time construction activity.
