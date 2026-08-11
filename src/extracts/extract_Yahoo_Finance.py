import yfinance as yf
from src.config import START_DATE, END_DATE
import logging


def get_yahoo_finance_data(yahoo_ticker):
    try:
        data = yf.download(
            yahoo_ticker, start=START_DATE, end=END_DATE, progress=False
        )

        if data.empty:
            logging.warning(
                f"No data found for ticker '{yahoo_ticker}' between {START_DATE} and {END_DATE}."
            )
            return None

        elif "Close" not in data.columns:
            logging.warning(
                f"Invalid data structure for '{yahoo_ticker}'. 'Close' column is missing."
            )
            return None

        logging.info(
            f"Successfully fetched {len(data)} rows for ticker '{yahoo_ticker}'."
        )
        return data

    except Exception as e:
        logging.error(
            f"Unexpected error while fetching data for '{yahoo_ticker}': {str(e)}"
        )
        return None
