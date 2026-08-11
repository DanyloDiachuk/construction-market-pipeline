from datetime import datetime, timezone


def transform_yahoo_finance_data(raw_data, yahoo_ticker) -> list[dict]:
    current_time = datetime.now(timezone.utc)
    result = []
    ticker = yahoo_ticker
    loaded_at = current_time
    df = raw_data
    for idx, row in df.iterrows():
        trade_date = idx.date()
        close = row[("Close", yahoo_ticker)]
        volume = row[("Volume", yahoo_ticker)]
        raw = {
            "observation_date": trade_date,
            "ticker": ticker,
            "close_price": close,
            "volume": volume,
            "loaded_at": loaded_at
        }
        result.append(raw)
    return result
