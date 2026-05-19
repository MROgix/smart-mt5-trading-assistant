from config import RISK_PROFILE, RISK_PROFILES, RR_TARGET, SL_BUFFER_POINTS, MAX_LOT_PER_TRADE


def get_account_balance(mt5):
    account = mt5.account_info()
    if account is None:
        return None
    return account.balance


def calculate_risk_money(balance):
    if balance is None:
        return None

    profile = RISK_PROFILES.get(RISK_PROFILE, RISK_PROFILES["SAFE"])
    risk_percent = profile["risk_percent"]

    return balance * (risk_percent / 100)


def get_active_risk_profile():
    profile = RISK_PROFILES.get(RISK_PROFILE, RISK_PROFILES["SAFE"])
    return RISK_PROFILE, profile


def normalize_lot(lot, symbol_info):
    min_lot = symbol_info.volume_min
    max_lot = symbol_info.volume_max
    step = symbol_info.volume_step

    lot = max(min_lot, min(lot, max_lot, MAX_LOT_PER_TRADE))
    lot = round(lot / step) * step

    return round(lot, 2)


def calculate_lot_size(symbol_info, risk_money, risk_distance):
    if risk_money is None or risk_distance <= 0:
        return None

    tick_value = symbol_info.trade_tick_value
    tick_size = symbol_info.trade_tick_size

    if tick_value <= 0 or tick_size <= 0:
        return None

    loss_per_1_lot = (risk_distance / tick_size) * tick_value

    if loss_per_1_lot <= 0:
        return None

    raw_lot = risk_money / loss_per_1_lot
    return normalize_lot(raw_lot, symbol_info)


def build_plan(signal, level, symbol_info, risk_money, scenario=False):
    point = symbol_info.point
    buffer_price = SL_BUFFER_POINTS * point

    current_price = symbol_info.ask if signal == "BUY" else symbol_info.bid
    entry_estimate = level if scenario else current_price

    if signal == "BUY":
        sl = level - buffer_price
        risk_distance = entry_estimate - sl
        tp = entry_estimate + (risk_distance * RR_TARGET)
    else:
        sl = level + buffer_price
        risk_distance = sl - entry_estimate
        tp = entry_estimate - (risk_distance * RR_TARGET)

    if risk_distance <= 0:
        return {
            "valid": False,
            "reason": "Risk distance nije validan."
        }

    lot_size = calculate_lot_size(symbol_info, risk_money, risk_distance)
    lot_warning = None

    if lot_size is not None and lot_size >= MAX_LOT_PER_TRADE:
        lot_warning = f"LOT je ograničen max limitom: {MAX_LOT_PER_TRADE}"
    
    estimated_loss = risk_money
    estimated_profit = risk_money * RR_TARGET if risk_money is not None else None

    return {
        "valid": True,
        "scenario": scenario,
        "signal": signal,
        "entry_estimate": round(entry_estimate, 2),
        "sl": round(sl, 2),
        "tp": round(tp, 2),
        "risk_distance": round(risk_distance, 2),
        "risk_money": round(risk_money, 2) if risk_money is not None else None,
        "lot_size": lot_size,
        "lot_warning": lot_warning,
        "estimated_loss": round(estimated_loss, 2) if estimated_loss is not None else None,
        "estimated_profit": round(estimated_profit, 2) if estimated_profit is not None else None,
        "rr": RR_TARGET,
        "reason": (
            "Ovo je scenario plan ako se setup potvrdi. Trade se još ne otvara."
            if scenario
            else "Risk plan izračunat za validan setup."
        )
    }


def calculate_trade_plan(signal_data, symbol_info, balance):
    signal = signal_data.get("raw_signal")
    level = signal_data.get("level")
    risk_money = calculate_risk_money(balance)

    if level is None:
        return {
            "valid": False,
            "reason": "Nema nivoa za risk plan."
        }

    if signal in ["BUY", "SELL"]:
        return build_plan(signal, level, symbol_info, risk_money, scenario=False)

    reason = signal_data.get("reason", "")

    if "SELL nije validan" in reason:
        return build_plan("SELL", level, symbol_info, risk_money, scenario=True)

    if "BUY nije validan" in reason:
        return build_plan("BUY", level, symbol_info, risk_money, scenario=True)

    return {
        "valid": False,
        "reason": "Nema validnog scenarija za risk plan."
    }