from config import PARTIAL_CLOSE_PERCENT, BE_TRIGGER_R, FINAL_TP_R


def build_trade_management_plan(trade_plan):
    if not trade_plan.get("valid"):
        return {
            "valid": False,
            "reason": "Nema validnog trade plana za trade management."
        }

    entry = trade_plan["entry_estimate"]
    sl = trade_plan["sl"]
    signal = trade_plan["signal"]
    risk_distance = trade_plan["risk_distance"]

    if signal == "BUY":
        be_trigger_price = entry + (risk_distance * BE_TRIGGER_R)
        final_tp_price = entry + (risk_distance * FINAL_TP_R)
    else:
        be_trigger_price = entry - (risk_distance * BE_TRIGGER_R)
        final_tp_price = entry - (risk_distance * FINAL_TP_R)

    return {
        "valid": True,
        "signal": signal,
        "entry": entry,
        "initial_sl": sl,
        "be_trigger_price": round(be_trigger_price, 2),
        "new_sl_after_be": entry,
        "partial_close_percent": PARTIAL_CLOSE_PERCENT,
        "final_tp_price": round(final_tp_price, 2),
        "rules": [
            f"Kada cena dođe do {BE_TRIGGER_R}R, zatvori {PARTIAL_CLOSE_PERCENT}% pozicije.",
            "Nakon partial close, pomeri SL na break-even.",
            f"Ostatak pozicije drži do {FINAL_TP_R}R ili do ručnog/structure exit-a."
        ]
    }