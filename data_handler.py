import MetaTrader5 as mt5
import pandas as pd


TIMEFRAMES = {
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
}


def get_rates(symbol: str, timeframe: str, bars: int) -> pd.DataFrame:
    tf = TIMEFRAMES.get(timeframe)

    if tf is None:
        raise ValueError(f"Nepoznat timeframe: {timeframe}")

    rates = mt5.copy_rates_from_pos(symbol, tf, 0, bars)

    if rates is None or len(rates) == 0:
        raise RuntimeError(f"Nema candle podataka za {symbol} {timeframe}")

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")

    return df