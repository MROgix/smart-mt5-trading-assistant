from datetime import datetime
from config import TRADING_SESSIONS


def is_in_trading_session(now=None):
    if now is None:
        now = datetime.now()

    current_time = now.strftime("%H:%M")

    for start, end in TRADING_SESSIONS:
        if start <= current_time <= end:
            return True, f"Trenutno je dozvoljena sesija: {start}-{end}"

    return False, "Van dozvoljene trading sesije."