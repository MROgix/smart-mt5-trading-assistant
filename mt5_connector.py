import MetaTrader5 as mt5
from config import SYMBOL, MAGIC_NUMBER, ORDER_DEVIATION

MT5_PATH = r"C:\Users\Administrator\Desktop\MT5_smartbot\terminal64.exe"


def connect_mt5():
    if not mt5.initialize(path=MT5_PATH):
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")

    account = mt5.account_info()
    if account is None:
        raise RuntimeError("MT5 nije povezan na nalog.")

    print(f"MT5 connected | Account: {account.login} | Balance: {account.balance}")
    return True


def shutdown_mt5():
    mt5.shutdown()


def ensure_symbol(symbol: str):
    info = mt5.symbol_info(symbol)

    if info is None:
        raise RuntimeError(f"Symbol ne postoji u MT5: {symbol}")

    if not info.visible:
        if not mt5.symbol_select(symbol, True):
            raise RuntimeError(f"Ne mogu da aktiviram symbol: {symbol}")

    return info


def get_spread_points(symbol: str):
    tick = mt5.symbol_info_tick(symbol)
    info = mt5.symbol_info(symbol)

    if tick is None or info is None:
        return None

    spread = (tick.ask - tick.bid) / info.point
    return spread
    
    from config import SYMBOL, MAGIC_NUMBER, ORDER_DEVIATION


def get_open_positions(symbol=SYMBOL):
    positions = mt5.positions_get(symbol=symbol)
    if positions is None:
        return []
    return list(positions)


def open_market_order(symbol, signal, lot, sl, tp):
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return False, "Nema tick podataka."

    order_type = mt5.ORDER_TYPE_BUY if signal == "BUY" else mt5.ORDER_TYPE_SELL
    price = tick.ask if signal == "BUY" else tick.bid

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(lot),
        "type": order_type,
        "price": price,
        "sl": float(sl),
        "tp": float(tp),
        "deviation": ORDER_DEVIATION,
        "magic": MAGIC_NUMBER,
        "comment": "Smart MT5 Bot V1",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    result = mt5.order_send(request)

    if result is None:
        return False, f"order_send failed: {mt5.last_error()}"

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        return False, f"Order rejected | retcode={result.retcode} | comment={result.comment}"

    return True, f"Order opened | ticket={result.order} | price={price}"