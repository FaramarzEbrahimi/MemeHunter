# ============================================================
# MEMEHUNTER AI V2
# REAL OPEN INTEREST ENGINE
# ============================================================

import requests
import json
import os
import time

from config import BINANCE_FUTURES_URL


HISTORY_FILE = "data/oi_history.json"



def load_history():

    if not os.path.exists(HISTORY_FILE):

        return {}


    try:

        with open(
            HISTORY_FILE,
            "r"
        ) as f:

            return json.load(f)


    except:

        return {}





def save_history(data):


    with open(
        HISTORY_FILE,
        "w"
    ) as f:


        json.dump(
            data,
            f,
            indent=4
        )





def get_open_interest(symbol):


    url = f"{BINANCE_FUTURES_URL}/fapi/v1/openInterest"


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
                data["openInterest"]
            )


        except:


            if attempt < 2:

                time.sleep(2)


            else:

                return 0





def get_oi_change(symbol):


    current_oi = get_open_interest(symbol)



    if current_oi == 0:

        return 0



    history = load_history()



    previous_oi = history.get(
        symbol,
        current_oi
    )



    change = (

        (current_oi - previous_oi)

        /

        previous_oi

    ) * 100



    history[symbol] = current_oi


    save_history(history)



    return round(
        change,
        2
    )





if __name__ == "__main__":


    symbol = "BTCUSDT"


    print(
        "OI:",
        get_open_interest(symbol)
    )


    print(
        "OI CHANGE:",
        get_oi_change(symbol),
        "%"
    )