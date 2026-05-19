from config import SYMBOL, H1_BARS, M15_BARS, M5_BARS, EMA_PERIOD, SWING_WINDOW, MAX_SPREAD_POINTS

from mt5_connector import connect_mt5, shutdown_mt5, ensure_symbol, get_spread_points
from data_handler import get_rates
from indicators import add_ema, add_atr
from market_structure import find_swings, detect_h1_trend
from strategy import generate_signal
import MetaTrader5 as mt5
from risk_manager import calculate_trade_plan, get_account_balance, get_active_risk_profile
from trade_manager import build_trade_management_plan
from execution_engine import execute_trade_if_allowed
import time
from config import LOOP_MODE, CHECK_INTERVAL_SECONDS


def print_debug(h1, m15, m5, h1_trend, trend_reason, m15_trend, m15_reason, signal_data, spread, trade_plan, management_plan, execution_result ):
    h1_highs = h1[h1["swing_high"] == True].tail(3)
    h1_lows = h1[h1["swing_low"] == True].tail(3)

    m5_highs = m5[m5["swing_high"] == True].tail(3)
    m5_lows = m5[m5["swing_low"] == True].tail(3)

    last_m5 = m5.iloc[-1]
    prev_m5 = m5.iloc[-2]

    print("\n==============================")
    print(f"SYMBOL: {SYMBOL}")
    print(f"SPREAD: {spread:.1f} points" if spread is not None else "SPREAD: unknown")

    print("\n--- H1 ANALIZA ---")
    print(f"H1 TREND: {h1_trend}")
    print(f"RAZLOG: {trend_reason}")
    print(f"LAST CLOSE: {h1.iloc[-1]['close']}")
    print(f"EMA200: {h1.iloc[-1][f'ema_{EMA_PERIOD}']:.2f}")

    print("\nH1 poslednji swing high nivoi:")
    if len(h1_highs) > 0:
        for _, row in h1_highs.iterrows():
            print(f"- {row['time']} | high: {row['high']}")
    else:
        print("- Nema swing high nivoa")

    print("\nH1 poslednji swing low nivoi:")
    if len(h1_lows) > 0:
        for _, row in h1_lows.iterrows():
            print(f"- {row['time']} | low: {row['low']}")
    else:
        print("- Nema swing low nivoa")
        
    print("\n--- M15 ANALIZA ---")
    print(f"M15 TREND: {m15_trend}")
    print(f"RAZLOG: {m15_reason}")
    print(f"LAST CLOSE: {m15.iloc[-1]['close']}")
    print(f"EMA200: {m15.iloc[-1][f'ema_{EMA_PERIOD}']:.2f}")

    m15_highs = m15[m15["swing_high"] == True].tail(3)
    m15_lows = m15[m15["swing_low"] == True].tail(3)

    print("\nM15 poslednji swing high nivoi:")
    
    if len(m15_highs) > 0:
        for _, row in m15_highs.iterrows():
            print(f"- {row['time']} | high: {row['high']}")
    else:
        print("- Nema swing high nivoa")

    print("\nM15 poslednji swing low nivoi:")
    
    if len(m15_lows) > 0:
        for _, row in m15_lows.iterrows():
            print(f"- {row['time']} | low: {row['low']}")
    else:
        print("- Nema swing low nivoa")    

    print("\n--- M5 ANALIZA ---")
    print("M5 poslednji swing high nivoi:")
    if len(m5_highs) > 0:
        for _, row in m5_highs.iterrows():
            print(f"- {row['time']} | high: {row['high']}")
    else:
        print("- Nema swing high nivoa")

    print("\nM5 poslednji swing low nivoi:")
    if len(m5_lows) > 0:
        for _, row in m5_lows.iterrows():
            print(f"- {row['time']} | low: {row['low']}")
    else:
        print("- Nema swing low nivoa")

    print("\nPrethodna M5 sveća:")
    print(f"time: {prev_m5['time']}")
    print(f"open: {prev_m5['open']} | high: {prev_m5['high']} | low: {prev_m5['low']} | close: {prev_m5['close']}")

    print("\nPoslednja M5 sveća:")
    print(f"time: {last_m5['time']}")
    print(f"open: {last_m5['open']} | high: {last_m5['high']} | low: {last_m5['low']} | close: {last_m5['close']}")

    print("\n--- ODLUKA ---")
    print(f"SIGNAL: {signal_data['signal']}")
    print(f"LEVEL: {signal_data['level']}")
    print(f"RAZLOG: {signal_data['reason']}")
    print(f"RAW SIGNAL: {signal_data['raw_signal']}")
    print(f"SETUP SCORE: {signal_data['score']}/100")
    print(f"SESSION: {signal_data['session']}")
    print("\nSCORE DETAILS:")
    for detail in signal_data["score_details"]:
        print(f"- {detail}")
        
    print("\n--- MARKET STATUS ---")

    market_status = []

    if h1_trend == "BULLISH":
        market_status.append("Bullish trend")
    elif h1_trend == "BEARISH":
        market_status.append("Bearish trend")
    else:
        market_status.append("Range / unclear trend")

    if spread is not None and spread <= MAX_SPREAD_POINTS:
        market_status.append("spread OK")
    else:
        market_status.append("spread problem")

    if "Van dozvoljene" in signal_data["session"]:
        market_status.append("outside session")
    else:
        market_status.append("inside session")

    print("MARKET STATUS: " + ", ".join(market_status))


    print("\n--- NEXT CONDITION ---")

    if h1_trend == "BEARISH" and signal_data["level"] is not None:
        print(f"Čekam SELL setup:")
        print(f"- cena treba da sweepuje high iznad {signal_data['level']}")
        print(f"- zatim da zatvori ispod {signal_data['level']}")
        print("- nakon toga treba bearish confirmation candle")

    elif h1_trend == "BULLISH" and signal_data["level"] is not None:
        print(f"Čekam BUY setup:")
        print(f"- cena treba da sweepuje low ispod {signal_data['level']}")
        print(f"- zatim da zatvori iznad {signal_data['level']}")
        print("- nakon toga treba bullish confirmation candle")

    else:
        print("Čekam da H1 trend postane jasan.")    
    
    

    if h1_trend == "RANGE":
        print("- Nema trejda jer H1 trend nije dovoljno čist.")

    if spread is not None and spread > MAX_SPREAD_POINTS:
        print("- Nema trejda jer je spread prevelik.")

    if signal_data["signal"] == "NO TRADE":
        print("- Bot čeka bolji setup. Nema forsiranja ulaza.")

    print("==============================\n")
    
    print("\n--- PRE-TRADE RISK PLAN ---")
    
    profile_name, profile = get_active_risk_profile()
    print(f"RISK PROFILE: {profile_name}")
    print(f"RISK PERCENT: {profile['risk_percent']}%")

    if trade_plan["valid"]:
        print(f"DIRECTION: {trade_plan['signal']}")
        print(f"ENTRY ESTIMATE: {trade_plan['entry_estimate']}")
        print(f"SL: {trade_plan['sl']}")
        print(f"TP: {trade_plan['tp']}")
        print(f"RR: 1:{trade_plan['rr']}")
        print(f"RISK MONEY: {trade_plan['risk_money']}")
        print(f"LOT SIZE: {trade_plan['lot_size']}")
        if trade_plan.get("lot_warning"):
            print(f"LOT WARNING: {trade_plan['lot_warning']}")
        print(f"ESTIMATED LOSS: -{trade_plan['estimated_loss']}$")
        print(f"ESTIMATED PROFIT: +{trade_plan['estimated_profit']}$")
        print(f"RISK DISTANCE: {trade_plan['risk_distance']}")
        print(f"NOTE: {trade_plan['reason']}")
    else:
        print(trade_plan["reason"])
        
        
    print("\n--- TRADE MANAGEMENT PLAN ---")

    if management_plan["valid"]:
        print(f"DIRECTION: {management_plan['signal']}")
        print(f"ENTRY: {management_plan['entry']}")
        print(f"INITIAL SL: {management_plan['initial_sl']}")
        print(f"BE TRIGGER PRICE: {management_plan['be_trigger_price']}")
        print(f"NEW SL AFTER BE: {management_plan['new_sl_after_be']}")
        print(f"PARTIAL CLOSE: {management_plan['partial_close_percent']}%")
        print(f"FINAL TP PRICE: {management_plan['final_tp_price']}")

        print("\nMANAGEMENT RULES:")
        for rule in management_plan["rules"]:
            print(f"- {rule}")

    else:
        print(management_plan["reason"])
        
        execution_result = execute_trade_if_allowed(signal_data, trade_plan)

from datetime import datetime
from config import DETAILED_OUTPUT_MIN_SCORE


last_status = {
    "h1_trend": None,
    "m15_trend": None,
    "signal": None
}


def should_print_detailed(h1_trend, m15_trend, signal_data, execution_result):
    global last_status

    signal = signal_data.get("signal")
    score = signal_data.get("score", 0)

    detailed = False

    if execution_result.get("executed"):
        detailed = True

    if signal in ["BUY", "SELL"]:
        detailed = True

    if score >= DETAILED_OUTPUT_MIN_SCORE:
        detailed = True

    if last_status["h1_trend"] != h1_trend:
        detailed = True

    if last_status["m15_trend"] != m15_trend:
        detailed = True

    last_status = {
        "h1_trend": h1_trend,
        "m15_trend": m15_trend,
        "signal": signal
    }

    return detailed


def print_short_status(symbol, h1_trend, m15_trend, signal_data, spread):
    now = datetime.now().strftime("%H:%M:%S")

    reason = signal_data.get("reason", "")

    short_reason = "No reason"

    if "SELL nije validan" in reason:
        short_reason = "Čeka SELL liquidity sweep"

    elif "BUY nije validan" in reason:
        short_reason = "Čeka BUY liquidity sweep"

    elif "Van dozvoljene trading sesije" in signal_data.get("session", ""):
        short_reason = "Van trading session"

    elif "H1 trend nije dovoljno jasan" in reason:
        short_reason = "H1 trend nije jasan"

    elif "MTF konflikt" in reason:
        short_reason = "MTF konflikt"

    elif signal_data.get("signal") in ["BUY", "SELL"]:
        short_reason = "VALID SETUP"

    print(
        f"[{now}] "
        f"{symbol} | "
        f"H1={h1_trend} | "
        f"M15={m15_trend} | "
        f"SIGNAL={signal_data.get('signal')} | "
        f"SCORE={signal_data.get('score')}/100 | "
        f"SPREAD={spread:.1f} | "
        f"{short_reason}"
    )
    

def main():
    try:
        connect_mt5()
        symbol_info = ensure_symbol(SYMBOL)

        spread = get_spread_points(SYMBOL)

        h1 = get_rates(SYMBOL, "H1", H1_BARS)
        m15 = get_rates(SYMBOL, "M15", M15_BARS)
        m5 = get_rates(SYMBOL, "M5", M5_BARS)

        h1 = add_ema(h1, EMA_PERIOD)
        h1 = find_swings(h1, SWING_WINDOW)
        
        m15 = add_ema(m15, EMA_PERIOD)
        m15 = find_swings(m15, SWING_WINDOW)

        m5 = add_atr(m5)
        m5 = find_swings(m5, SWING_WINDOW)

        h1_trend, trend_reason = detect_h1_trend(h1, EMA_PERIOD)
        m15_trend, m15_reason = detect_h1_trend(m15, EMA_PERIOD)
        signal_data = generate_signal(h1_trend, m15_trend, m5, spread, symbol_info)
        balance = get_account_balance(mt5)
        trade_plan = calculate_trade_plan(signal_data, symbol_info, balance)
        management_plan = build_trade_management_plan(trade_plan)
        execution_result = execute_trade_if_allowed(signal_data, trade_plan)

        if should_print_detailed(h1_trend, m15_trend, signal_data, execution_result):
            print_debug(h1, m15, m5, h1_trend, trend_reason, m15_trend, m15_reason, signal_data, spread, trade_plan, management_plan, execution_result)
        else:
            print_short_status(SYMBOL, h1_trend, m15_trend, signal_data, spread)

    except Exception as e:
        print(f"ERROR: {e}")

    finally:
        shutdown_mt5()


if __name__ == "__main__":
    if LOOP_MODE:
        while True:
            main()
            print(f"Čekam {CHECK_INTERVAL_SECONDS} sekundi do sledeće provere...\n")
            time.sleep(CHECK_INTERVAL_SECONDS)
    else:
        main()