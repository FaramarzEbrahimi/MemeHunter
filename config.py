# ============================================================
# MEMEHUNTER AI V2
# CONFIGURATION FILE
# ============================================================

# Binance Futures API
BINANCE_FUTURES_URL = "https://fapi.binance.com"


# ============================================================
# SCANNER SETTINGS
# ============================================================

# Number of symbols to analyze
MAX_SYMBOLS = 100

# Parallel workers
MAX_WORKERS = 10


# ============================================================
# TIMEFRAMES
# ============================================================

TIMEFRAMES = {
    "fast": "5m",
    "medium": "15m",
    "slow": "1h"
}


# ============================================================
# MARKET FILTER
# ============================================================

# Minimum 24h volume (USDT)
MIN_VOLUME = 20_000_000


# ============================================================
# INDICATORS SETTINGS
# ============================================================

RSI_PERIOD = 14

EMA_FAST = 20

EMA_SLOW = 50

ATR_PERIOD = 14


# ============================================================
# VOLUME ANALYSIS
# ============================================================

# Volume multiplier
VOLUME_SPIKE_MULTIPLIER = 2.5


# ============================================================
# PROBABILITY ENGINE
# ============================================================

# Minimum score to show signal

MIN_SIGNAL_SCORE = 60


# Score weights

WEIGHTS = {

    "OI_CHANGE": 25,

    "FUNDING": 20,

    "LIQUIDATION": 15,

    "VOLUME": 15,

    "BTC_FILTER": 10,

    "EMA": 10,

    "RSI": 5

}


# ============================================================
# RISK MANAGEMENT
# ============================================================

DEFAULT_RISK_PERCENT = 1

DEFAULT_RR = 3


# ============================================================
# LOG SETTINGS
# ============================================================

ENABLE_LOG = True

LOG_FILE = "logs/memehunter.log"