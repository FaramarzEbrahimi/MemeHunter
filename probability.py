# ============================================================
# MEMEHUNTER AI V4.1
# SMART PROBABILITY ENGINE
# MEME REVERSAL HUNTER
# ============================================================


def calculate_probability(indicators, market_data=None):


    market_data = market_data or {}


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    # ========================================================
    # MARKET DATA
    # ========================================================


    funding = market_data.get(
        "funding",
        0
    )


    oi_change = market_data.get(
        "oi_change",
        0
    )


    market_type = market_data.get(
        "market_type",
        ""
    )


    change = market_data.get(
        "change",
        0
    )



    # ========================================================
    # RSI
    # ========================================================


    rsi = indicators.get(
        "rsi",
        50
    )


    if rsi >= 75:


        short_score += 25

        short_reasons.append(
            "Extreme RSI Overbought"
        )


    elif rsi >= 65:


        short_score += 15

        short_reasons.append(
            "RSI Overbought"
        )


    elif rsi <= 30:


        long_score += 25

        long_reasons.append(
            "Extreme RSI Oversold"
        )


    elif rsi <= 35:


        long_score += 15

        long_reasons.append(
            "RSI Oversold"
        )



    # ========================================================
    # EMA TREND
    # ========================================================


    trend = indicators.get(
        "ema_trend",
        ""
    )


    if trend == "BEARISH":


        short_score += 15

        short_reasons.append(
            "Bearish Trend"
        )


    elif trend == "BULLISH":


        long_score += 15

        long_reasons.append(
            "Bullish Trend"
        )



    # ========================================================
    # FUNDING
    # ========================================================


    if funding >= 0.0003:


        short_score += 20

        short_reasons.append(
            "Long Crowd Overloaded"
        )


    elif funding > 0:


        short_score += 10

        short_reasons.append(
            "Positive Funding"
        )


    elif funding <= -0.0003:


        long_score += 20

        long_reasons.append(
            "Short Crowd Overloaded"
        )



    # ========================================================
    # OPEN INTEREST
    # ========================================================


    if oi_change > 0.5:


        long_score += 10

        short_score += 10


        long_reasons.append(
            "OI Expansion"
        )


        short_reasons.append(
            "OI Expansion"
        )



    elif oi_change < -0.1:


        if market_type == "PUMP":


            short_score += 25


            short_reasons.append(
                "OI Falling After Pump"
            )



        elif market_type == "DUMP":


            long_score += 25


            long_reasons.append(
                "OI Falling After Dump"
            )



    # ========================================================
    # PUMP CONTEXT
    # ========================================================


    if market_type == "PUMP":


        if change >= 50:


            short_score += 40

            short_reasons.append(
                "Extreme Pump +50%"
            )


        elif change >= 30:


            short_score += 35

            short_reasons.append(
                "Strong Pump +30%"
            )


        elif change >= 20:


            short_score += 30

            short_reasons.append(
                "Strong Pump Context"
            )


        elif change >= 10:


            short_score += 20

            short_reasons.append(
                "Pump Context"
            )



    # ========================================================
    # DUMP RECOVERY
    # ========================================================


    if market_type == "DUMP":


        if change <= -50:


            long_score += 40

            long_reasons.append(
                "Extreme Dump Recovery"
            )


        elif change <= -30:


            long_score += 30

            long_reasons.append(
                "Heavy Dump Recovery"
            )


        elif change <= -15:


            long_score += 20

            long_reasons.append(
                "Dump Recovery"
            )



    # ========================================================
    # VOLUME SPIKE
    # ========================================================


    if indicators.get(
        "volume_spike",
        False
    ):


        long_score += 10

        short_score += 10


        long_reasons.append(
            "Volume Spike"
        )


        short_reasons.append(
            "Volume Spike"
        )



    # ========================================================
    # LIMIT
    # ========================================================


    long_score = min(
        long_score,
        100
    )


    short_score = min(
        short_score,
        100
    )



    return {


        "long_probability": int(long_score),


        "short_probability": int(short_score),


        "long_reasons": long_reasons,


        "short_reasons": short_reasons


    }





# ============================================================
# SIGNAL
# ============================================================


def get_signal(probability):


    if probability["long_probability"] > probability["short_probability"]:


        return "LONG"



    return "SHORT"