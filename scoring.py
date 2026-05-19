from config import MAX_SPREAD_POINTS, ATR_PERIOD, MIN_ATR_POINTS, MAX_ATR_POINTS


def candle_momentum_score(candle):
    candle_range = candle["high"] - candle["low"]
    body = abs(candle["close"] - candle["open"])

    if candle_range <= 0:
        return 0, "Candle range je 0."

    ratio = body / candle_range

    if ratio >= 0.70:
        return 20, f"Jak momentum candle. Body/range={ratio:.2f}"

    if ratio >= 0.50:
        return 12, f"Srednji momentum candle. Body/range={ratio:.2f}"

    return 0, f"Slab momentum candle. Body/range={ratio:.2f}"


def spread_score(spread):
    if spread is None:
        return 0, "Spread nepoznat."

    if spread <= MAX_SPREAD_POINTS * 0.5:
        return 10, f"Spread odličan: {spread:.1f} points"

    if spread <= MAX_SPREAD_POINTS:
        return 5, f"Spread prihvatljiv: {spread:.1f} points"

    return -20, f"Spread prevelik: {spread:.1f} points"


def session_score(in_session):
    if in_session:
        return 15, "Trading sesija je aktivna."

    return -30, "Van trading sesije."


def trend_score(h1_trend):
    if h1_trend in ["BULLISH", "BEARISH"]:
        return 30, f"H1 trend jasan: {h1_trend}"

    return 0, "H1 trend nije jasan."


def liquidity_score(signal):
    if signal in ["BUY", "SELL"]:
        return 25, "Liquidity sweep validan."

    return 0, "Liquidity sweep nije validan."


def final_decision(score, raw_signal):
    if raw_signal == "NO TRADE":
        return "NO TRADE"

    if score >= 70:
        return raw_signal

    return "NO TRADE"
    
    from config import ATR_PERIOD, MIN_ATR_POINTS, MAX_ATR_POINTS


def atr_score(df, symbol_info=None):
    atr_col = f"atr_{ATR_PERIOD}"

    if atr_col not in df.columns:
        return 0, "ATR nije izračunat."

    atr_value = df.iloc[-1][atr_col]

    if symbol_info is not None:
        atr_points = atr_value / symbol_info.point
    else:
        atr_points = atr_value

    if atr_points < MIN_ATR_POINTS:
        return -20, f"ATR prenizak: {atr_points:.1f} points. Market je slab/choppy."

    if atr_points > MAX_ATR_POINTS:
        return -10, f"ATR previsok: {atr_points:.1f} points. Market je previše haotičan."

    return 15, f"ATR normalan: {atr_points:.1f} points."
    
def mtf_score(h1_trend, m15_trend):
    if h1_trend == "RANGE" or m15_trend == "RANGE":
        return 0, f"MTF slab: H1={h1_trend}, M15={m15_trend}"

    if h1_trend == m15_trend:
        return 20, f"MTF potvrda dobra: H1 i M15 su {h1_trend}"

    return -15, f"MTF konflikt: H1={h1_trend}, M15={m15_trend}"