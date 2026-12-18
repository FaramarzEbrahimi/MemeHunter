# ============================================================
# MEMEHUNTER AI V2
# EXHAUSTION ENGINE V2
# ============================================================


def detect_pump_exhaustion(df):


    result = {


        "side": None,


        "score": 0,


        "reasons": []

    }



    if df is None or len(df) < 30:

        return result




    last = df.iloc[-1]


    avg_volume = df["volume"].mean()



    volume_ratio = (

        last["volume"]

        /

        avg_volume

    )



    price_change = (

        last["close"]

        -

        df["close"].iloc[-20]

    ) / df["close"].iloc[-20] * 100






    # ========================================================
    # Volume Climax
    # ========================================================


    if volume_ratio > 3:



        result["score"] += 10


        result["reasons"].append(

            "Volume Climax"

        )






    # ========================================================
    # Strong Pump Extension
    # ========================================================


    if price_change > 10:



        result["side"] = "SHORT"


        result["score"] += 15


        result["reasons"].append(

            "Price Extension"

        )






    # ========================================================
    # Weak Candle After Pump
    # ========================================================


    candle_strength = abs(

        last["close"]

        -

        last["open"]

    )



    candle_range = (

        last["high"]

        -

        last["low"]

    )



    if candle_range > 0:



        body_ratio = (

            candle_strength

            /

            candle_range

        )



        if body_ratio < 0.3 and price_change > 5:



            result["side"] = "SHORT"


            result["score"] += 10


            result["reasons"].append(

                "Momentum Exhaustion"

            )






    return result