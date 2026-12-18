# ============================================================
# MEMEHUNTER V7.5
# BINANCE WRAPPER
# ============================================================

from api.binance_client import get


# ============================================================
# KLINES
# ============================================================

def get_klines(symbol, interval, limit=200):

    try:

        return get(

            "/fapi/v1/klines",

            params={

                "symbol": symbol,

                "interval": interval,

                "limit": limit

            },

            timeout=10

        )

    except Exception as e:

        print(

            f"KLINE ERROR: {symbol} {interval}",

            e

        )

        return []


# ============================================================
# TICKER
# ============================================================

def get_ticker_24h():

    try:

        return get(

            "/fapi/v1/ticker/24hr",

            timeout=15

        )

    except Exception as e:

        print(

            "TICKER ERROR:",

            e

        )

        return []


# ============================================================
# OPEN INTEREST
# ============================================================

def get_open_interest(symbol):

    try:

        return get(

            "/fapi/v1/openInterest",

            params={

                "symbol": symbol

            },

            timeout=10

        )

    except Exception as e:

        print(

            f"OI ERROR: {symbol}",

            e

        )

        return None