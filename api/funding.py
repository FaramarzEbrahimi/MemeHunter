# ============================================================
# MEMEHUNTER AI V2
# FUNDING RATE API
# ============================================================

import requests

from config import BINANCE_FUTURES_URL



def get_funding_rate(symbol):

    url = f"{BINANCE_FUTURES_URL}/fapi/v1/premiumIndex"


    params = {

        "symbol": symbol

    }


    try:

        response = requests.get(

            url,

            params=params,

            timeout=10

        )


        data = response.json()


        funding = float(

            data["lastFundingRate"]

        )


        return funding



    except Exception as e:


        print(

            "FUNDING ERROR:",

            symbol,

            e

        )


        return 0



def funding_signal(symbol):


    funding = get_funding_rate(symbol)



    result = {


        "funding": funding,


        "positive": False,


        "negative": False

    }



    if funding > 0.0005:


        result["positive"] = True



    elif funding < -0.0005:


        result["negative"] = True



    return result



if __name__ == "__main__":


    print(

        get_funding_rate(

            "BTCUSDT"

        )

    )