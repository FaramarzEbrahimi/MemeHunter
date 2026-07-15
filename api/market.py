# ============================================================
# MEMEHUNTER AI V2
# MARKET DATA API
# ============================================================

import requests
import pandas as pd

from config import BINANCE_FUTURES_URL



# ------------------------------------------------------------
# Get Candlestick Data
# ------------------------------------------------------------

def get_klines(
    symbol,
    interval="5m",
    limit=100
):

    url = f"{BINANCE_FUTURES_URL}/fapi/v1/klines"


    params = {

        "symbol": symbol,

        "interval": interval,

        "limit": limit

    }


    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )


        response.raise_for_status()


        data = response.json()



        df = pd.DataFrame(
            data,
            columns=[
                "open_time",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "close_time",
                "quote_volume",
                "trades",
                "taker_buy_base",
                "taker_buy_quote",
                "ignore"
            ]
        )



        # Convert numbers

        numeric_columns = [

            "open",
            "high",
            "low",
            "close",
            "volume"

        ]


        for col in numeric_columns:

            df[col] = pd.to_numeric(
                df[col]
            )



        return df



    except Exception as e:


        print(
            "KLINE ERROR:",
            symbol,
            e
        )


        return None



# ------------------------------------------------------------
# Simple Market Test
# ------------------------------------------------------------

def test_market_data(symbol="BTCUSDT"):


    df = get_klines(
        symbol
    )


    if df is not None:


        print(
            "✅ Market Data OK:",
            symbol
        )


        print(
            df.tail()
        )


        return True



    else:

        print(
            "❌ Market Data Failed"
        )

        return False



if __name__ == "__main__":

    test_market_data()