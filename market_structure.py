def find_swings(df, window: int = 2):
    df = df.copy()
    df["swing_high"] = False
    df["swing_low"] = False

    for i in range(window, len(df) - window):
        high = df.loc[i, "high"]
        low = df.loc[i, "low"]

        left_highs = df.loc[i - window:i - 1, "high"]
        right_highs = df.loc[i + 1:i + window, "high"]

        left_lows = df.loc[i - window:i - 1, "low"]
        right_lows = df.loc[i + 1:i + window, "low"]

        if high > left_highs.max() and high > right_highs.max():
            df.loc[i, "swing_high"] = True

        if low < left_lows.min() and low < right_lows.min():
            df.loc[i, "swing_low"] = True

    return df


def detect_h1_trend(df, ema_period: int = 200):
    ema_col = f"ema_{ema_period}"

    swing_highs = df[df["swing_high"] == True].tail(2)
    swing_lows = df[df["swing_low"] == True].tail(2)

    if len(swing_highs) < 2 or len(swing_lows) < 2:
        return "RANGE", "Nema dovoljno swing high/low tačaka."

    last_close = df.iloc[-1]["close"]
    last_ema = df.iloc[-1][ema_col]

    prev_high = swing_highs.iloc[-2]["high"]
    last_high = swing_highs.iloc[-1]["high"]

    prev_low = swing_lows.iloc[-2]["low"]
    last_low = swing_lows.iloc[-1]["low"]

    if last_close > last_ema and last_high > prev_high and last_low > prev_low:
        return "BULLISH", "Cena je iznad EMA200 + pravi HH i HL."

    if last_close < last_ema and last_high < prev_high and last_low < prev_low:
        return "BEARISH", "Cena je ispod EMA200 + pravi LH i LL."

    return "RANGE", "Struktura nije dovoljno jasna."