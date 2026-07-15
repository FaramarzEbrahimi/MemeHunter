# ============================================================
# MEMEHUNTER AI V2
# WHALE PRESSURE ENGINE
# CVD APPROXIMATION
# ============================================================


def analyze_whale_pressure(df):


    result = {

        "score": 0,

        "side": None,

        "reasons": []

    }



    if df is None or len(df) < 20:

        return result





    # آخرین کندل

    last = df.iloc[-1]



    close_now = last["close"]


    close_prev = df["close"].iloc[-10]



    price_change = (

        (close_now - close_prev)

        /

        close_prev

    ) * 100





    # حجم خرید تقریبی

    buy_volume = df["taker_buy_base"].iloc[-1]


    total_volume = df["volume"].iloc[-1]



    if total_volume == 0:

        return result



    buy_ratio = (

        buy_volume / total_volume

    ) * 100






    # ----------------------------
    # Whale Buying
    # ----------------------------


    if (

        buy_ratio > 60

        and

        price_change < 0

    ):


        result["score"] += 20


        result["side"] = "LONG"


        result["reasons"].append(

            "Whale Buying Pressure"

        )






    # ----------------------------
    # Whale Selling
    # ----------------------------


    elif (

        buy_ratio < 40

        and

        price_change > 0

    ):


        result["score"] += 20


        result["side"] = "SHORT"


        result["reasons"].append(

            "Whale Selling Pressure"

        )







    # ----------------------------
    # CVD Approximation
    # ----------------------------


    recent_buy = (

        df["taker_buy_base"]

        .iloc[-10:]

        .sum()

    )


    recent_volume = (

        df["volume"]

        .iloc[-10:]

        .sum()

    )



    if recent_volume > 0:



        cvd_ratio = (

            recent_buy /

            recent_volume

        ) * 100




        if cvd_ratio > 65:


            result["score"] += 10


            result["reasons"].append(

                "Positive CVD"

            )



        elif cvd_ratio < 35:


            result["score"] += 10


            result["reasons"].append(

                "Negative CVD"

            )





    return result