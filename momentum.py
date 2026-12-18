# ============================================================
# MEMEHUNTER AI V6.4
# MOMENTUM ENGINE
#
# FIXED: Changed 5M to 3M for faster detection
# ============================================================

from api.market import get_klines


def calculate_change(df):

    if df is None or len(df) < 2:
        return 0


    first = df.iloc[0]["close"]

    last = df.iloc[-1]["close"]


    change = (
        (last - first)
        /
        first
        *
        100
    )


    return round(change, 2)



def get_momentum(symbol):


    result = {

        "3m": 0,   # ← تغییر از 5m به 3m

        "15m": 0,

        "30m": 0,

        "1h": 0,

        "status": "NORMAL"

    }



    try:


        timeframes = {

            "3m": "3m",   # ← تغییر از 5m به 3m

            "15m": "15m",

            "30m": "30m",

            "1h": "1h"

        }



        scores = []



        for name, interval in timeframes.items():


            df = get_klines(

                symbol,

                interval=interval,

                limit=50

            )


            change = calculate_change(df)


            result[name] = change


            scores.append(change)



        total = sum(scores)



        if total > 10:


            result["status"] = "STRONG"



        elif total > 3:


            result["status"] = "ACTIVE"



        elif total < -10:


            result["status"] = "DUMP"



        else:


            result["status"] = "NORMAL"



    except Exception as e:


        print(

            "MOMENTUM ERROR:",

            symbol,

            e

        )



    return result