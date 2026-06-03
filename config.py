# ============================================================
# XAUUSD Trading Bot - Configuration
# ============================================================

import os
from dotenv import load_dotenv

load_dotenv()

# --- MT5 Account Details (Exness) ---
MT5_LOGIN    = "Your MT5 Login"
MT5_PASSWORD = "MT5_PASSWORD"
MT5_SERVER   = "Exness-MT5Trial9"
MT5_PATH     = r"C:\Program Files\MetaTrader 5\terminal64.exe"

# --- Trading Parameters ---
SYMBOL       = "XAUUSD"
TIMEFRAME    = "H1"          # SMC strategy runs on H1
HTF_TIMEFRAME = "H4"
MAGIC_NUMBER = 234002

# --- Data ---
NUM_BARS = 500
H4_BARS  = 100

# --- Risk Management ---
RISK_PERCENT_PER_TRADE     = 1.0
MAX_DAILY_DRAWDOWN_PERCENT = 5.0
CHECK_INTERVAL_SECONDS     = 300  # 5 minutes

# --- Trading Sessions (UTC) ---
LONDON_SESSION_START = 8
LONDON_SESSION_END = 16
NEWYORK_SESSION_START = 13
NEWYORK_SESSION_END = 21

# --- News Filter ---
NEWS_FILTER_ENABLED        = True
NEWS_FILTER_WINDOW_MINUTES = 30

# --- Logging ---
LOG_FILE = "trade_log.txt"

# --- API Security ---
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 1 week

# --- Scalper / SMC Specific Parameters ---
SCALPER_SL_PIPS         = 30.0   # Stop Loss distance in pips (e.g., 30 pips = $3.00 movement on Gold)
SCALPER_TP_PIPS         = 90.0   # Take Profit distance in pips (maintains your 1:3 RR ratio)
SCALPER_MAX_SPREAD_PIPS = 5.0    # Maximum allowable spread in pips to enter a trade
MAX_OPEN_TRADES         = 2      # Maximum simultaneous open trades allowed by the bot