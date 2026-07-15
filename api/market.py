# ============================================================
# MEMEHUNTER AI V2
# BINANCE MARKET API
# STABLE CONNECTION VERSION
# ============================================================


import requests
import time
import pandas as pd


from config import BINANCE_FUTURES_URL





# ------------------------------------------------------------
# Safe Request
# ------------------------------------------------------------

def safe_request(url, params=None, retries=3):


    for attempt in range(retries):

        try:


            response = requests.get(

                url,

                params=params,

                timeout=8

            )


            response.raise_for_status()


            return response.json()



        except Exception as e:


            print(

                "API RETRY",

                attempt + 1,

                "/",

                retries

            )


            time.sleep(2)



    return None







# ------------------------------------------------------------
# Get Klines
# ------------------------------------------------------------

def get_klines(

        symbol,

        interval="5m",

        limit=100

):


    url = (

        BINANCE_FUTURES_URL

        +

        "/fapi/v1/klines"

    )



    params = {


        "symbol": symbol,


        "interval": interval,


        "limit": limit

    }




    data = safe_request(

        url,

        params

    )



    if data is None:


        print(

            "KLINE FAILED:",

            symbol

        )


        return None





    try:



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





        numeric_columns = [

            "open",

            "high",

            "low",

            "close",

            "volume",

            "taker_buy_base",

            "taker_buy_quote"

        ]





        for col in numeric_columns:


            df[col] = df[col].astype(float)





        return df





    except Exception as e:


        print(

            "DATA ERROR:",

            symbol,

            e

        )


        return None