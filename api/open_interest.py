# ============================================================
# MEMEHUNTER AI V2
# OPEN INTEREST API
# ============================================================

import requests

from config import BINANCE_FUTURES_URL



def get_open_interest(symbol):


    url = f"{BINANCE_FUTURES_URL}/fapi/v1/openInterest"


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



        oi = float(

            data["openInterest"]

        )



        return oi



    except Exception as e:


        print(

            "OI ERROR:",

            symbol,

            e

        )


        return 0





def oi_signal(symbol):


    oi = get_open_interest(symbol)



    result = {


        "open_interest": oi,


        "valid": False

    }



    if oi > 0:


        result["valid"] = True



    return result





if __name__ == "__main__":


    print(

        get_open_interest(

            "BTCUSDT"

        )

    )