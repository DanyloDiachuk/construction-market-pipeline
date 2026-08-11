import datetime

START_DATE = "2000-01-01"

END_DATE = datetime.datetime.now().strftime("%Y-%m-%d")

FRED_SERIES_ID = {"materials": "WPUSI012011",
                  "housing_starts": "HOUST"}

FRED_URL = "https://api.stlouisfed.org/fred"

EUROSTAT_DATA_CODE = {"house_price_index": "prc_hpi_q",
                      "building_permits_area_sqm": "sts_cobp_q"}

EUROSTAT_BUILDING_TYPE_ID = {"residential_buildings": "CPA_F41001",
                             "office_buildings": "CPA_F410023"}

EUROSTAT_PURCHASE = {"new_houses": "DW_NEW",
                     "existing_houses": "DW_EXST"}

EUROSTAT_QUARTERLY_INDEX = {"house_price_data": "I15_Q",
                            "building_permits_data": "I21"}

EUROSTAT_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"

YAHOO_FINANCE_TICKERS = ["ITB", "XHB"]

OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"

EUROPEAN_CITIES_WEATHER = [
    {
        "name": "Warsaw",
        "latitude": 52.23,
        "longitude": 21.01
    },
    {
        "name": "Berlin",
        "latitude": 52.52,
        "longitude": 13.41
    },
    {
        "name": "Madrid",
        "latitude": 40.42,
        "longitude": -3.70
    },
    {
        "name": "Helsinki",
        "latitude": 60.17,
        "longitude": 24.93
    },
    {
        "name": "Paris",
        "latitude": 48.85,
        "longitude": 2.35
    },
]
