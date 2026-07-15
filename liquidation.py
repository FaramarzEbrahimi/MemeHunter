# ============================================================
# MEMEHUNTER AI V2
# LIQUIDATION ENGINE V2
# ============================================================



def detect_liquidation_pressure(df):


    result = {


        "side": None,


        "score": 0,


        "reasons": []

    }



    if df is None or len(df) < 20:

        return result





    current = df.iloc[-1]


    previous = df.iloc[-5]



    price_change = (

        current["close"]

        -

        previous["close"]

    ) / previous["close"] * 100



    volume_change = (

        current["volume"]

        /

        previous["volume"]

    )





    # --------------------------------------------------------
    # LONG LIQUIDATION
    # Price falling + high volume
    # --------------------------------------------------------


    if (

        price_change < -1

        and

        volume_change > 1.5

    ):


        result["side"] = "LONG"


        result["score"] = 15


        result["reasons"].append(

            "Long Liquidation Pressure"

        )



        return result





    # --------------------------------------------------------
    # SHORT LIQUIDATION
    # Price rising + high volume
    # --------------------------------------------------------


    if (

        price_change > 1

        and

        volume_change > 1.5

    ):


        result["side"] = "SHORT"


        result["score"] = 15


        result["reasons"].append(

            "Short Liquidation Pressure"

        )



        return result





    return result