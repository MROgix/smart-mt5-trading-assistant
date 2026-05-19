SYMBOL = "XAUUSD"

ATR_PERIOD = 14

MIN_ATR_POINTS = 80
MAX_ATR_POINTS = 600

H1_BARS = 300
M5_BARS = 200
M15_BARS = 250

EMA_PERIOD = 200
SWING_WINDOW = 2

LOOP_MODE = True
CHECK_INTERVAL_SECONDS = 60 #30 15

LIVE_TRADING = True
MAGIC_NUMBER = 20260517
ORDER_DEVIATION = 30
MIN_SCORE_TO_TRADE = 75
MAX_OPEN_POSITIONS = 1

#RISK_PERCENT = 0.5
MAX_LOT_PER_TRADE = 2.0
RR_TARGET = 2.0
SL_BUFFER_POINTS = 50

RISK_PROFILE = "SAFE"

RISK_PROFILES = {
    "SAFE": {
        "risk_percent": 0.5,
        "min_score": 70,
        "max_trades_per_day": 2
    },
    "BALANCED": {
        "risk_percent": 1.0,
        "min_score": 75,
        "max_trades_per_day": 3
    },
    "AGGRESSIVE": {
        "risk_percent": 2.0,
        "min_score": 80,
        "max_trades_per_day": 4
    }
}

PARTIAL_CLOSE_PERCENT = 50
BE_TRIGGER_R = 1.0
FINAL_TP_R = 2.0

MAX_SPREAD_POINTS = 80

DETAILED_OUTPUT_MIN_SCORE = 70

TRADING_SESSIONS = [
    ("08:00", "11:00"),
    ("14:30", "17:30"),
]