# ============================================================
# MEMEHUNTER AI V2
# FUNDING RATE API
# ============================================================

import requests
import time

from config import BINANCE_FUTURES_URL



def get_funding_rate(symbol):

    url = f"{BINANCE_FUTURES_URL}/fapi/v1/premiumIndex"


    params = {
        "symbol": symbol
    }


    for attempt in range(3):

        try:


            response = requests.get(

                url,

                params=params,

                timeout=20

            )


            data = response.json()


            return float(

                data["lastFundingRate"]

            )


        except Exception as e:


            if attempt < 2:

                time.sleep(2)

                continue



            print(

                "FUNDING ERROR:",

                symbol

            )


            return 0