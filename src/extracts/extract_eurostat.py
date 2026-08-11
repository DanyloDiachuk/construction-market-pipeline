import requests
import logging
from src.config import EUROSTAT_QUARTERLY_INDEX, EUROSTAT_URL
import time


def get_eurostat_data(data_code, filter_param, filter_value, frequency, extra_filter=None):
    extra = f"&{extra_filter}" if extra_filter else ""
    url = f"{EUROSTAT_URL}/{data_code}?format=JSON&lang=EN&unit={frequency}&{filter_param}={filter_value}{extra}"
    delays = [10, 60, 300]
    total_attempts = 1 + len(delays)
    for attempt in range(1, total_attempts + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data is None:
                raise ValueError(
                    "Data is missing in the API response.")
            return data

        except Exception as e:
            logging.warning(f"Attempt {attempt} failed: {e}")
            if attempt < total_attempts:
                next_delay = delays[attempt - 1]
                logging.info(
                    f"Waiting {next_delay} seconds before attempt {attempt + 1}...")
                time.sleep(next_delay)
    logging.error("All attempts failed")
    return None
