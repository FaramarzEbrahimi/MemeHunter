# ============================================================
# MEMEHUNTER AI V2
# BINANCE FUTURES API CONNECTION
# ============================================================

import requests

from config import BINANCE_FUTURES_URL


# ------------------------------------------------------------
# Get Binance Futures Exchange Information
# ------------------------------------------------------------

def get_exchange_info():

    url = f"{BINANCE_FUTURES_URL}/fapi/v1/exchangeInfo"

    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        return response.json()


    except Exception as e:

        print("BINANCE EXCHANGE ERROR:", e)

        return None



# ------------------------------------------------------------
# Get Active USDT Futures Symbols
# ------------------------------------------------------------

def get_usdt_symbols():

    data = get_exchange_info()

    symbols = []


    if not data:

        return symbols


    for item in data["symbols"]:


        if (
            item["quoteAsset"] == "USDT"
            and item["status"] == "TRADING"
        ):

            symbols.append(
                item["symbol"]
            )


    return symbols



# ------------------------------------------------------------
# Test Connection
# ------------------------------------------------------------

def test_connection():

    data = get_exchange_info()


    if data:

        print(
            "✅ Binance Futures Connection Successful"
        )

        symbols = get_usdt_symbols()


        print(
            "Active USDT Futures:",
            len(symbols)
        )


        return True


    else:

        print(
            "❌ Binance Connection Failed"
        )

        return False