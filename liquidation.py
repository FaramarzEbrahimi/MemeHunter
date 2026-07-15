# ============================================================
# MEMEHUNTER AI V2
# LIQUIDATION PRESSURE ENGINE
# Binance Futures Approximation
# ============================================================



def detect_liquidation_pressure(df):


    result = {


        "score": 0,


        "side": None,


        "reasons": []

    }



    if df is None or len(df) < 20:


        return result






    # ----------------------------
    # Price Movement
    # ----------------------------


    current_price = df["close"].iloc[-1]


    old_price = df["close"].iloc[-20]



    price_change = (

        (current_price - old_price)

        /

        old_price

    ) * 100






    # ----------------------------
    # Volume Expansion
    # ----------------------------


    avg_volume = (

        df["volume"]

        .iloc[-20:]

        .mean()

    )


    current_volume = df["volume"].iloc[-1]






    volume_ratio = 0



    if avg_volume > 0:


        volume_ratio = (

            current_volume /

            avg_volume

        )






    # ----------------------------
    # Long Liquidation Pressure
    # ----------------------------


    if (

        price_change < -5

        and

        volume_ratio > 2

    ):



        result["score"] += 15


        result["side"] = "LONG"


        result["reasons"].append(

            "Long Liquidation Pressure"

        )







    # ----------------------------
    # Short Liquidation Pressure
    # ----------------------------


    elif (

        price_change > 5

        and

        volume_ratio > 2

    ):



        result["score"] += 15


        result["side"] = "SHORT"


        result["reasons"].append(

            "Short Liquidation Pressure"

        )






    return result