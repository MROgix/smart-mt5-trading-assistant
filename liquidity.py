def detect_sweep_low(df):
    swings = df[df["swing_low"] == True]

    if len(swings) < 1 or len(df) < 3:
        return {
            "valid": False,
            "level": None,
            "reason": "Nema prethodnog swing low nivoa."
        }

    level = swings.iloc[-1]["low"]

    sweep_candle = df.iloc[-2]
    confirmation = df.iloc[-1]

    sweep_low = sweep_candle["low"]
    sweep_close = sweep_candle["close"]

    swept = (
        sweep_low < level and
        sweep_close > level
    )

    candle_range = confirmation["high"] - confirmation["low"]
    body = abs(confirmation["close"] - confirmation["open"])

    bullish_confirmation = (
        confirmation["close"] > confirmation["open"]
        and candle_range > 0
        and body / candle_range >= 0.5
    )

    if not swept:
        return {
            "valid": False,
            "level": level,
            "reason": (
                f"BUY nije validan.\n"
                f"Potrebno: low < {level} i close > {level}.\n"
                f"Trenutno: low={sweep_low}, close={sweep_close}."
            )
        }

    if not bullish_confirmation:
        return {
            "valid": False,
            "level": level,
            "reason": (
                "Sweep low postoji, ali nema bullish confirmation candle."
            )
        }

    return {
        "valid": True,
        "level": level,
        "reason": (
            "Validan BUY setup.\n"
            "Detektovan liquidity sweep low + bullish confirmation."
        )
    }


def detect_sweep_high(df):
    swings = df[df["swing_high"] == True]

    if len(swings) < 1 or len(df) < 3:
        return {
            "valid": False,
            "level": None,
            "reason": "Nema prethodnog swing high nivoa."
        }

    level = swings.iloc[-1]["high"]

    sweep_candle = df.iloc[-2]
    confirmation = df.iloc[-1]

    sweep_high = sweep_candle["high"]
    sweep_close = sweep_candle["close"]

    swept = (
        sweep_high > level and
        sweep_close < level
    )

    candle_range = confirmation["high"] - confirmation["low"]
    body = abs(confirmation["close"] - confirmation["open"])

    bearish_confirmation = (
        confirmation["close"] < confirmation["open"]
        and candle_range > 0
        and body / candle_range >= 0.5
    )

    if not swept:
        return {
            "valid": False,
            "level": level,
            "reason": (
                f"SELL nije validan.\n"
                f"Potrebno: high > {level} i close < {level}.\n"
                f"Trenutno: high={sweep_high}, close={sweep_close}."
            )
        }

    if not bearish_confirmation:
        return {
            "valid": False,
            "level": level,
            "reason": (
                "Sweep high postoji, ali nema bearish confirmation candle."
            )
        }

    return {
        "valid": True,
        "level": level,
        "reason": (
            "Validan SELL setup.\n"
            "Detektovan liquidity sweep high + bearish confirmation."
        )
    }