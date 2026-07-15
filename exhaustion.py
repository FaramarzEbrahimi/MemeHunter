# ============================================================
# MEMEHUNTER AI V2
# PUMP EXHAUSTION ENGINE
# ============================================================


def detect_pump_exhaustion(df):


    result = {


        "score": 0,


        "reasons": []

    }



    if df is None or len(df) < 20:


        return result





    # آخرین قیمت ها

    close_now = df["close"].iloc[-1]


    close_20 = df["close"].iloc[-20]



    change = (

        (close_now - close_20)

        /

        close_20

    ) * 100





    # -------------------------
    # Strong Pump
    # -------------------------


    if change > 15:


        result["score"] += 15


        result["reasons"].append(

            "Strong Pump"

        )





    # -------------------------
    # Momentum slowing
    # -------------------------


    last_candle = df.iloc[-1]


    previous = df.iloc[-2]



    if (

        last_candle["close"]

        <

        previous["close"]

        and

        last_candle["high"]

        >

        previous["high"]

    ):



        result["score"] += 15


        result["reasons"].append(

            "Price Rejection"

        )






    # -------------------------
    # Volume exhaustion
    # -------------------------


    avg_volume = (

        df["volume"]

        .iloc[-20:]

        .mean()

    )


    current_volume = df["volume"].iloc[-1]



    if current_volume > avg_volume * 2:



        result["score"] += 10


        result["reasons"].append(

            "Volume Exhaustion"

        )





    return result