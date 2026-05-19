def add_ema(df, period: int = 200):
    df = df.copy()
    df[f"ema_{period}"] = df["close"].ewm(span=period, adjust=False).mean()
    return df


def add_atr(df, period: int = 14):
    df = df.copy()

    df["prev_close"] = df["close"].shift(1)

    df["tr1"] = df["high"] - df["low"]
    df["tr2"] = abs(df["high"] - df["prev_close"])
    df["tr3"] = abs(df["low"] - df["prev_close"])

    df["true_range"] = df[["tr1", "tr2", "tr3"]].max(axis=1)
    df[f"atr_{period}"] = df["true_range"].rolling(window=period).mean()

    return df