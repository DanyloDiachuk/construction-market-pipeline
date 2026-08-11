import logging
import pandas as pd
from datetime import date
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from src.db import get_engine


def insert_on_conflict_nothing(table, conn, keys, data_iter):
    data = [dict(zip(keys, row)) for row in data_iter]
    stmt = insert(table.table).values(data)
    stmt = stmt.on_conflict_do_nothing()
    result = conn.execute(stmt)
    return result.rowcount


def load_stg_data(table_name: str, rows, engine):
    try:
        df = pd.DataFrame(rows)
        row_count = len(df)

        with engine.begin() as conn:
            df.to_sql(
                name=table_name,
                con=conn,
                if_exists="append",
                index=False,
                method=insert_on_conflict_nothing,
                chunksize=1000
            )

        logging.info(
            f"Successfully inserted {row_count} rows into {table_name}")
        return True

    except OperationalError as e:
        logging.error(
            f"Database connection error while inserting into {table_name}: {e}"
        )
        return False

    except SQLAlchemyError as e:
        logging.error(f"SQL error while inserting into {table_name}: {e}")
        return False

    except Exception as e:
        logging.critical(
            f"Unexpected error in load_stg_data for {table_name}: {e}"
        )
        return False


def populate_dim_country(raw_data, engine):
    try:
        labels = raw_data["dimension"]["geo"]["category"]["label"]
        countries = {code: name for code, name in labels.items()
                     if not code.startswith("EA") and not code.startswith("EU")}
        rows = [{"country_code": code, "country_name": name}
                for code, name in countries.items()]
        rows.append({"country_code": "US", "country_name": "United States"})
        query = text("""
            INSERT INTO dim_country 
            (country_name, country_code)
            VALUES 
            (:country_name, :country_code)
            ON CONFLICT(country_code) DO NOTHING
        """)
        with engine.begin() as conn:
            conn.execute(query, rows)
        logging.info(
            f"Successfully inserted {len(rows)} rows into dim_country")
        return True

    except OperationalError as e:
        logging.error(
            f"Database connection error while inserting into dim_country: {e}"
        )
        return False

    except SQLAlchemyError as e:
        logging.error(f"SQL error while inserting into dim_country: {e}")
        return False

    except Exception as e:
        logging.critical(
            f"Unexpected error in loading data into dim_country: {e}"
        )
        return False


def quarter_to_date(period):
    split_date = period.split("-Q")
    year = int(split_date[0])
    quarter = int(split_date[1])
    month = quarter * 3 - 2
    return date(year, month, 1)


def populate_dim_date(engine):
    try:
        query = text("""
            SELECT DISTINCT observation_date FROM stg_fred_construction
            UNION
            SELECT DISTINCT observation_date FROM stg_yahoo_etf;
        """)
        with engine.begin() as conn:
            result = conn.execute(query)
            dates = result.fetchall()
        dates_list = [row[0] for row in dates]

        query = text("""
            SELECT DISTINCT period FROM stg_eurostat_hpi;
        """)
        with engine.begin() as conn:
            result = conn.execute(query)
            periods = result.fetchall()
        periods_list = []
        for period in periods:
            data = quarter_to_date(period[0])
            periods_list.append(data)
        dates_and_perios = list(set(dates_list + periods_list))
        dates_result = []
        for dates in dates_and_perios:
            year = dates.year
            month = dates.month
            quarter = (month - 1) // 3 + 1
            dates_to_insert = {
                "observation_date": dates,
                "year": year,
                "quarter": quarter,
                "month": month
            }
            dates_result.append(dates_to_insert)
        query = text("""
                INSERT INTO dim_date 
                (observation_date, year, quarter, month)
                VALUES 
                (:observation_date, :year, :quarter, :month)
                ON CONFLICT(observation_date) DO NOTHING
            """)
        with engine.begin() as conn:
            conn.execute(query, dates_result)
        logging.info(
            f"Successfully inserted {len(dates_result)} rows into dim_date")
        return True

    except OperationalError as e:
        logging.error(
            f"Database connection error while inserting into dim_date: {e}"
        )
        return False

    except SQLAlchemyError as e:
        logging.error(f"SQL error while inserting into dim_date: {e}")
        return False

    except Exception as e:
        logging.critical(
            f"Unexpected error in loading data into dim_date: {e}"
        )
        return False


def populate_fact_tables(engine):
    try:
        queries = [
            text("""INSERT INTO fact_house_prices (country_id, date_id, hpi_value, purchase_type, loaded_at)
                SELECT 
                    dim_country.country_id, 
                    dim_date.date_id, 
                    stg_eurostat_hpi.hpi_value, 
                    stg_eurostat_hpi.purchase_type,
                    NOW() AS loaded_at
                FROM stg_eurostat_hpi
                LEFT JOIN dim_country 
                    ON stg_eurostat_hpi.country_code = dim_country.country_code
                LEFT JOIN dim_date 
                    ON MAKE_DATE(CAST(SPLIT_PART(period, '-Q', 1) AS INT), CAST(SPLIT_PART(period, '-Q', 2) AS INT) * 3 - 2, 1) = dim_date.observation_date
                ON CONFLICT (country_id, date_id, purchase_type) DO NOTHING;
            """),

            text("""INSERT INTO fact_building_permits (country_id, date_id, permits_area_sqm, building_type, loaded_at)
                SELECT 
                    dim_country.country_id, 
                    dim_date.date_id, 
                    stg_eurostat_permits.permits_area_sqm, 
                    stg_eurostat_permits.building_type,
                    NOW() AS loaded_at
                FROM stg_eurostat_permits
                LEFT JOIN dim_country 
                    ON stg_eurostat_permits.country_code = dim_country.country_code
                LEFT JOIN dim_date 
                    ON MAKE_DATE(CAST(SPLIT_PART(period, '-Q', 1) AS INT), CAST(SPLIT_PART(period, '-Q', 2) AS INT) * 3 - 2, 1) = dim_date.observation_date
                ON CONFLICT (country_id, date_id, building_type) DO NOTHING;
            """),

            text("""INSERT INTO fact_us_construction (country_id, date_id,series_id, value, loaded_at)
                SELECT 
                    dim_country.country_id, 
                    dim_date.date_id, 
                    stg_fred_construction.series_id, 
                    stg_fred_construction.value,
                    NOW() AS loaded_at
                FROM stg_fred_construction
                LEFT JOIN dim_country 
                    ON dim_country.country_code = 'US'
                LEFT JOIN dim_date 
                    ON stg_fred_construction.observation_date = dim_date.observation_date
                ON CONFLICT (country_id, date_id, series_id) DO NOTHING;
            """),

            text("""INSERT INTO fact_market_sentiment (country_id, date_id, ticker, close_price, volume, loaded_at)
                SELECT 
                    dim_country.country_id, 
                    dim_date.date_id, 
                    stg_yahoo_etf.ticker, 
                    stg_yahoo_etf.close_price,
                    stg_yahoo_etf.volume,
                    NOW() AS loaded_at
                FROM stg_yahoo_etf
                LEFT JOIN dim_country 
                    ON dim_country.country_code = 'US'
                LEFT JOIN dim_date 
                    ON stg_yahoo_etf.observation_date = dim_date.observation_date
                ON CONFLICT (country_id, date_id, ticker) DO NOTHING;
            """),
        ]
        with engine.begin() as conn:
            for query in queries:
                conn.execute(query)
        logging.info(
            "Successfully populated all fact tables")
        return True

    except OperationalError as e:
        logging.error(
            f"Database connection error while inserting into fact tables: {e}"
        )
        return False

    except SQLAlchemyError as e:
        logging.error(f"SQL error while inserting into fact tables: {e}")
        return False

    except Exception as e:
        logging.critical(
            f"Unexpected error in loading data into fact tables: {e}"
        )
        return False
