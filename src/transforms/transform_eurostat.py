from datetime import datetime, timezone


def transform_eurostat_data(raw_data, house_purchase_type, value_name, type_column_name) -> list[dict]:
    current_time = datetime.now(timezone.utc)
    loaded_at = current_time
    purchase_type = house_purchase_type
    result = []
    geo_index = raw_data["dimension"]["geo"]["category"]["index"]
    time_index = raw_data["dimension"]["time"]["category"]["index"]
    inverted_geo = {v: k for k, v in geo_index.items()}
    inverted_time = {v: k for k, v in time_index.items()}
    quarter_count = len(raw_data["dimension"]["time"]["category"]["index"])
    for k, v in raw_data["value"].items():
        id = k
        value = float(v)
        geo_idx = int(k) // quarter_count
        time_idx = int(k) % quarter_count
        raw = {
            "country_code": inverted_geo.get(geo_idx),
            "period": inverted_time.get(time_idx),
            value_name: value,
            type_column_name: purchase_type,
            "loaded_at": loaded_at
        }
        result.append(raw)
    return result
