from liquidity import detect_sweep_low, detect_sweep_high
from scoring import (
    candle_momentum_score,
    spread_score,
    session_score,
    trend_score,
    liquidity_score,
    atr_score,
    mtf_score,
    final_decision
)

from session_filter import is_in_trading_session


def generate_signal(h1_trend: str, m15_trend: str, m5_df, spread=None, symbol_info=None):
    in_session, session_reason = is_in_trading_session()

    raw_signal = "NO TRADE"
    level = None
    reasons = []

    if h1_trend == "BULLISH":
        result = detect_sweep_low(m5_df)
        level = result["level"]

        if result["valid"]:
            raw_signal = "BUY"

        reasons.append(result["reason"])

    elif h1_trend == "BEARISH":
        result = detect_sweep_high(m5_df)
        level = result["level"]

        if result["valid"]:
            raw_signal = "SELL"

        reasons.append(result["reason"])

    else:
        reasons.append("H1 trend nije dovoljno jasan.")

    confirmation_candle = m5_df.iloc[-1]

    score = 0
    score_details = []

    points, text = trend_score(h1_trend)
    score += points
    score_details.append(f"{points:+} | {text}")
    
    points, text = mtf_score(h1_trend, m15_trend)
    score += points
    score_details.append(f"{points:+} | {text}")

    points, text = liquidity_score(raw_signal)
    score += points
    score_details.append(f"{points:+} | {text}")

    points, text = candle_momentum_score(confirmation_candle)
    score += points
    score_details.append(f"{points:+} | {text}")

    points, text = session_score(in_session)
    score += points
    score_details.append(f"{points:+} | {text}")

    points, text = spread_score(spread)
    score += points
    score_details.append(f"{points:+} | {text}")
    
    points, text = atr_score(m5_df, symbol_info)
    score += points
    score_details.append(f"{points:+} | {text}")

    final_signal = final_decision(score, raw_signal)

    if final_signal == "NO TRADE" and raw_signal in ["BUY", "SELL"]:
        reasons.append(f"Setup postoji, ali score nije dovoljan. Score={score}/100.")

    return {
        "signal": final_signal,
        "raw_signal": raw_signal,
        "level": level,
        "score": score,
        "score_details": score_details,
        "reason": "\n".join(reasons),
        "session": session_reason
    }