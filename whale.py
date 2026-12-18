# ============================================================
# MEMEHUNTER AI V2
# WHALE PRESSURE ENGINE V3
# ============================================================


def analyze_whale_pressure(df):

    result = {

        "side": None,

        "score": 0,

        "reasons": []

    }


    if df is None or len(df) < 30:

        return result



    current = df.iloc[-1]


    # ==============================
    # Volume Analysis
    # ==============================

    average_volume = (
        df["volume"]
        .rolling(20)
        .mean()
        .iloc[-1]
    )


    if average_volume == 0:

        return result



    volume_ratio = (

        current["volume"]

        /

        average_volume

    )



    # ==============================
    # Candle Strength
    # ==============================


    candle_change = (

        current["close"]

        -

        current["open"]

    ) / current["open"] * 100



    candle_range = (

        current["high"]

        -

        current["low"]

    )


    if candle_range == 0:

        return result



    body_strength = (

        abs(
            current["close"]
            -
            current["open"]
        )

        /

        candle_range

    )



    # ==============================
    # WHALE BUYING
    # ==============================


    if (

        volume_ratio > 2.5

        and

        candle_change > 1

        and

        body_strength > 0.6

    ):


        result["side"] = "BUY"

        result["score"] = 20

        result["reasons"].append(
            "Whale Buying Pressure"
        )



        return result



    # ==============================
    # WHALE SELLING
    # ==============================


    if (

        volume_ratio > 2.5

        and

        candle_change < -1

        and

        body_strength > 0.6

    ):


        result["side"] = "SELL"

        result["score"] = 20

        result["reasons"].append(
            "Whale Selling Pressure"
        )



        return result



    return result