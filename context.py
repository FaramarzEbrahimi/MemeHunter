# ============================================================
# MEMEHUNTER AI V2
# PUMP / DUMP CONTEXT ENGINE
# ============================================================


def analyze_market_context(df):


    result = {

        "pump_score": 0,

        "dump_score": 0,

        "reasons": []

    }



    if df is None or len(df) < 20:

        return result



    current = df.iloc[-1]


    previous = df.iloc[-10]



    change = (

        current["close"]

        -

        previous["close"]

    ) / previous["close"] * 100




    volume_ratio = (

        current["volume"]

        /

        df["volume"].mean()

    )




    # ========================================================
    # STRONG PUMP DETECTION
    # ========================================================


    if change > 8:


        result["pump_score"] += 20


        result["reasons"].append(

            "Strong Pump"

        )



    if volume_ratio > 2:


        result["pump_score"] += 15


        result["reasons"].append(

            "High Volume Pump"

        )





    # ========================================================
    # STRONG DUMP DETECTION
    # ========================================================


    if change < -8:


        result["dump_score"] += 20


        result["reasons"].append(

            "Strong Dump"

        )



    if volume_ratio > 2:


        result["dump_score"] += 15


        result["reasons"].append(

            "High Volume Dump"

        )



    return result