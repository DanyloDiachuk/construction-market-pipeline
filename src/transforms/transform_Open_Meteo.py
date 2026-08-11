from datetime import datetime, timezone, date


def transform_weather_data(raw_data: dict, city: dict) -> list[dict]:
    current_time = datetime.now(timezone.utc)
    loaded_at = current_time
    if not raw_data or "daily" not in raw_data:
        return []

    daily = raw_data["daily"]
    result = []

    city_name = city.get("name")
    for obs_date, temp_max, temp_min, precip_sum, precip_hours in zip(
        daily["time"],
        daily["temperature_2m_max"],
        daily["temperature_2m_min"],
        daily["precipitation_sum"],
        daily["precipitation_hours"]
    ):
        row = {
            "observation_date": date.fromisoformat(obs_date),
            "max_temperature": temp_max,
            "min_temperature": temp_min,
            "precipitation_sum": precip_sum,
            "precipitation_hours": precip_hours,
            "city": city_name,
            "loaded_at": loaded_at
        }
        result.append(row)

    return result
