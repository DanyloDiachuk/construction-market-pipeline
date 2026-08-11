from datetime import datetime, timezone, date


def transform_fred_data(raw_data, series) -> list[dict]:
    current_time = datetime.now(timezone.utc)
    result = []
    series_id = series
    loaded_at = current_time
    for obs in raw_data:
        if obs["value"] == ".":
            continue
        observation_date = date.fromisoformat(obs["date"])
        if series_id == "HOUST":
            value = float(obs["value"])*1000
        else:
            value = float(obs["value"])
        raw = {
            "observation_date": observation_date,
            "series_id": series_id,
            "value": value,
            "loaded_at": loaded_at
        }
        result.append(raw)
    return result
