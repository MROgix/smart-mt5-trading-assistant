from config import LIVE_TRADING, MIN_SCORE_TO_TRADE, MAX_OPEN_POSITIONS, SYMBOL
from mt5_connector import get_open_positions, open_market_order


def execute_trade_if_allowed(signal_data, trade_plan):
    signal = signal_data.get("signal")
    score = signal_data.get("score", 0)

    if signal not in ["BUY", "SELL"]:
        return {
            "executed": False,
            "reason": "Nema BUY/SELL signala."
        }

    if score < MIN_SCORE_TO_TRADE:
        return {
            "executed": False,
            "reason": f"Score nije dovoljan: {score}/{MIN_SCORE_TO_TRADE}."
        }

    if not trade_plan.get("valid"):
        return {
            "executed": False,
            "reason": "Trade plan nije validan."
        }

    if trade_plan.get("lot_size") is None:
        return {
            "executed": False,
            "reason": "Lot size nije validan."
        }

    open_positions = get_open_positions(SYMBOL)

    if len(open_positions) >= MAX_OPEN_POSITIONS:
        return {
            "executed": False,
            "reason": f"Već postoji otvorena pozicija za {SYMBOL}."
        }

    if not LIVE_TRADING:
        return {
            "executed": False,
            "reason": "LIVE_TRADING=False. Signal je validan, ali pravi trade nije otvoren."
        }

    success, message = open_market_order(
        symbol=SYMBOL,
        signal=signal,
        lot=trade_plan["lot_size"],
        sl=trade_plan["sl"],
        tp=trade_plan["tp"]
    )

    return {
        "executed": success,
        "reason": message
    }