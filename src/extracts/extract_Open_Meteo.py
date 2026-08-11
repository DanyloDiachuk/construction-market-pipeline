import logging
from src.config import OPEN_METEO_URL, START_DATE, END_DATE
import requests
import time


def get_weather_data(city: dict):
    url = f"{OPEN_METEO_URL}?latitude={city['latitude']}&longitude={city['longitude']}&start_date={START_DATE}&end_date={END_DATE}&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_hours&timezone=auto"
    delays = [10, 60, 300]
    total_attempts = 1 + len(delays)
    for attempt in range(1, total_attempts + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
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
