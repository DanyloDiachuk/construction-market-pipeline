import time
import schedule

from src.extracts import (
    extract_eurostat,
    extract_FRED,
    extract_Open_Meteo,
    extract_Yahoo_Finance
)
from src.transforms import (
    transform_eurostat,
    transform_FRED,
    transform_Open_Meteo,
    transform_Yahoo_Finance
)

from src.load import load_stg_data, populate_dim_country, populate_dim_date, populate_fact_tables
from src.db import get_engine, init_db
from src.config import FRED_SERIES_ID, EUROSTAT_DATA_CODE, EUROSTAT_PURCHASE, EUROSTAT_BUILDING_TYPE_ID, EUROSTAT_QUARTERLY_INDEX, YAHOO_FINANCE_TICKERS, EUROPEAN_CITIES_WEATHER

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%d/%m/%Y %H:%M:%S',
    encoding='utf-8'
)


def run_pipeline():
    engine = get_engine()
    init_db("sql/create_tables.sql", engine)

    for key, value in FRED_SERIES_ID.items():
        raw_fred = extract_FRED.get_fred_data(value)
        rows_fred = transform_FRED.transform_fred_data(
            raw_fred, key)
        load_stg_data("stg_fred_construction", rows_fred, engine)
    logging.info("Upload FRED data completed successfully!")

    for key, value in EUROSTAT_DATA_CODE.items():
        if value == "prc_hpi_q":
            for purchase_key, purchase_value in EUROSTAT_PURCHASE.items():
                raw_eurostat = extract_eurostat.get_eurostat_data(
                    value, "purchase", purchase_value, EUROSTAT_QUARTERLY_INDEX.get("house_price_data"))
                populate_dim_country(raw_eurostat, engine)
                rows_eurostat = transform_eurostat.transform_eurostat_data(
                    raw_eurostat, purchase_value, "hpi_value", "purchase_type")
                load_stg_data("stg_eurostat_hpi", rows_eurostat, engine)
        elif value == "sts_cobp_q":
            for building_key, building_value in EUROSTAT_BUILDING_TYPE_ID.items():
                raw_eurostat = extract_eurostat.get_eurostat_data(
                    value, "cpa2_1", building_value, EUROSTAT_QUARTERLY_INDEX.get("building_permits_data"), "indic_bt=BPRM_SQM&s_adj=NSA")
                rows_eurostat = transform_eurostat.transform_eurostat_data(
                    raw_eurostat, building_value, "permits_area_sqm", "building_type")
                load_stg_data("stg_eurostat_permits", rows_eurostat, engine)
                logging.info("Upload Eurostat_data completed successfully!")

    for ticker in YAHOO_FINANCE_TICKERS:
        raw_yahoo_finance = extract_Yahoo_Finance.get_yahoo_finance_data(
            ticker)
        rows_yahoo_finance = transform_Yahoo_Finance.transform_yahoo_finance_data(
            raw_yahoo_finance, ticker)
        load_stg_data("stg_yahoo_etf", rows_yahoo_finance, engine)
        logging.info("Upload Yahoo Finance data completed successfully!")

    populate_dim_date(engine)

    for city in EUROPEAN_CITIES_WEATHER:
        raw = extract_Open_Meteo.get_weather_data(city)
        rows_open_meteo = transform_Open_Meteo.transform_weather_data(
            raw, city)
        load_stg_data("stg_weather", rows_open_meteo, engine)
        time.sleep(15)
        logging.info("Upload Open Meteo data completed successfully!")

    populate_fact_tables(engine)
    logging.info("Upload fact data completed successfully!")


if __name__ == "__main__":
    time.sleep(10)
    try:
        run_pipeline()
    except Exception as e:
        logging.critical(f"Pipeline failed: {e}")

    schedule.every(30).days.do(run_pipeline)
    logging.info("Scheduler running. Waiting for task...")

    while True:
        schedule.run_pending()
        time.sleep(3600)
