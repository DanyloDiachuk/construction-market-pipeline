CREATE TABLE IF NOT EXISTS stg_eurostat_hpi (
    id SERIAL PRIMARY KEY,
    country_code VARCHAR(9),
    period VARCHAR(7),
    hpi_value FLOAT,
    purchase_type TEXT,
    loaded_at TIMESTAMP,
    UNIQUE(country_code, period, purchase_type)
);
CREATE TABLE IF NOT EXISTS stg_eurostat_permits(
    id SERIAL PRIMARY KEY,
    country_code VARCHAR(9),
    period VARCHAR(7),
    permits_area_sqm FLOAT,
    building_type TEXT,
    loaded_at TIMESTAMP,
    UNIQUE(country_code, period, building_type)
);
CREATE TABLE IF NOT EXISTS stg_fred_construction(
    id SERIAL PRIMARY KEY,
    observation_date DATE,
    series_id TEXT,
    value FLOAT,
    loaded_at TIMESTAMP,
    UNIQUE(observation_date, series_id)
);
CREATE TABLE IF NOT EXISTS stg_yahoo_etf(
    id SERIAL PRIMARY KEY,
    observation_date DATE,
    ticker TEXT,
    close_price FLOAT,
    volume BIGINT,
    loaded_at TIMESTAMP,
    UNIQUE(observation_date, ticker)
);
CREATE TABLE IF NOT EXISTS stg_weather(
    id SERIAL PRIMARY KEY,
    observation_date DATE,
    max_temperature FLOAT,
    min_temperature FLOAT,
    precipitation_sum FLOAT,
    precipitation_hours INT,
    city TEXT,
    loaded_at TIMESTAMP,
    UNIQUE(observation_date, city)
);
CREATE TABLE IF NOT EXISTS dim_country(
    country_id SERIAL PRIMARY KEY,
    country_name TEXT,
    country_code VARCHAR(9),
    UNIQUE(country_code)
);
CREATE TABLE IF NOT EXISTS dim_date(
    date_id SERIAL PRIMARY KEY,
    observation_date DATE,
    year SMALLINT,
    quarter SMALLINT,
    month SMALLINT,
    UNIQUE(observation_date)
);
CREATE TABLE IF NOT EXISTS fact_house_prices(
    id SERIAL PRIMARY KEY,
    country_id INT,
    date_id INT,
    hpi_value FLOAT,
    purchase_type TEXT,
    loaded_at TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    UNIQUE(country_id, date_id, purchase_type)
);
CREATE TABLE IF NOT EXISTS fact_building_permits(
    id SERIAL PRIMARY KEY,
    country_id INT,
    date_id INT,
    permits_area_sqm FLOAT,
    building_type TEXT,
    loaded_at TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    UNIQUE(country_id, date_id, building_type)
);
CREATE TABLE IF NOT EXISTS fact_us_construction(
    id SERIAL PRIMARY KEY,
    country_id INT,
    date_id INT,
    series_id TEXT,
    value FLOAT,
    loaded_at TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    UNIQUE(country_id, date_id, series_id)
);
CREATE TABLE IF NOT EXISTS fact_market_sentiment(
    id SERIAL PRIMARY KEY,
    country_id INT,
    date_id INT,
    ticker TEXT,
    close_price FLOAT,
    volume BIGINT,
    loaded_at TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    UNIQUE(country_id, date_id, ticker)
);