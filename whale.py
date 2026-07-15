# ============================================================
# MEMEHUNTER AI V2
# WHALE PRESSURE ENGINE V2
# ============================================================



def analyze_whale_pressure(df):


    result = {


        "side": None,


        "score": 0,


        "reasons": []

    }



    if df is None or len(df) < 20:

        return result




    current = df.iloc[-1]


    average_volume = df["volume"].mean()



    volume_ratio = (

        current["volume"]

        /

        average_volume

    )



    candle_change = (

        current["close"]

        -

        current["open"]

    ) / current["open"] * 100






    # ========================================================
    # Whale Buying
    # ========================================================


    if (

        volume_ratio > 2

        and

        candle_change > 1

    ):


        result["side"] = "BUY"


        result["score"] = 15


        result["reasons"].append(

            "Whale Buying Pressure"

        )


        return result






    # ========================================================
    # Whale Selling
    # ========================================================


    if (

        volume_ratio > 2

        and

        candle_change < -1

    ):


        result["side"] = "SELL"


        result["score"] = 15


        result["reasons"].append(

            "Whale Selling Pressure"

        )


        return result






    return result