# ============================================================
# MEMEHUNTER AI V2
# CONFIGURATION
# ============================================================


# Binance Futures

BINANCE_FUTURES_URL = "https://fapi.binance.com"



# ============================================================
# DEVELOPMENT MODE
# ============================================================

DEV_MODE = True



# فقط برای تست سریع

TEST_SYMBOLS = [

    "0GUSDT",
    "AKEUSDT",
    "KORUUSDT",
    "BILLUSDT",
    "LABUSDT",
    "SXTUSDT",
    "EVAAUSDT",
    "TUSDT",
    "BTCUSDT",
    "ETHUSDT"

]



# ============================================================
# SCANNER SETTINGS
# ============================================================


MAX_WORKERS = 5



TIMEFRAMES = {

    "fast": "5m",

    "medium": "15m",

    "slow": "1h"

}



# حداقل امتیاز برای نمایش سیگنال

MIN_SIGNAL_SCORE = 60
# ============================================================
# INDICATOR SETTINGS
# ============================================================


RSI_PERIOD = 14


EMA_FAST = 20


EMA_SLOW = 50


VOLUME_PERIOD = 20
# ============================================================
# INDICATOR SETTINGS
# ============================================================


RSI_PERIOD = 14


EMA_FAST = 20


EMA_SLOW = 50


VOLUME_PERIOD = 20


VOLUME_SPIKE_MULTIPLIER = 2