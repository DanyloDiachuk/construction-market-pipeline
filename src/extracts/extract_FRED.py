import requests
import logging
from src.config import START_DATE, END_DATE, FRED_URL
import time
import os
from dotenv import load_dotenv
load_dotenv()


def get_fred_data(series):
    url = f"{FRED_URL}/series/observations?series_id={series}&api_key={os.getenv('FRED_API')}&observation_start={START_DATE}&observation_end={END_DATE}&file_type=json"
    delays = [10, 60, 300]
    total_attempts = 1 + len(delays)
    for attempt in range(1, total_attempts + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            observations = data.get("observations")
            if observations is None:
                raise ValueError(
                    "Required key 'observations' is missing in the API response.")
            return observations

        except Exception as e:
            logging.warning(f"Attempt {attempt} failed: {e}")
            if attempt < total_attempts:
                next_delay = delays[attempt - 1]
                logging.info(
                    f"Waiting {next_delay} seconds before attempt {attempt + 1}...")
                time.sleep(next_delay)
    logging.error("All attempts failed")
    return None
