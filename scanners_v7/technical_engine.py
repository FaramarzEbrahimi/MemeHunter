# ============================================================
# MEMEHUNTER V7
# TECHNICAL ENGINE
# Weight: 5%
# RSI EMA MACD CONFIRMATION
# ============================================================


def calculate_technical_score(indicators):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    rsi = indicators.get(
        "rsi",
        50
    )


    ema = indicators.get(
        "ema_trend",
        ""
    )


    macd = indicators.get(
        "macd",
        ""
    )



    # ========================================================
    # RSI
    # ========================================================


    if rsi >= 75:


        short_score += 2


        short_reasons.append(
            "RSI Overbought"
        )



    elif rsi <= 25:


        long_score += 2


        long_reasons.append(
            "RSI Oversold"
        )




    # ========================================================
    # EMA
    # ========================================================


    if ema == "BULLISH":


        long_score += 1


        long_reasons.append(
            "EMA Bullish"
        )



    elif ema == "BEARISH":


        short_score += 1


        short_reasons.append(
            "EMA Bearish"
        )




    # ========================================================
    # MACD
    # ========================================================


    if macd == "BULLISH":


        long_score += 2


        long_reasons.append(
            "MACD Positive"
        )



    elif macd == "BEARISH":


        short_score += 2


        short_reasons.append(
            "MACD Negative"
        )




    return {


        "long_score":
            min(long_score,5),


        "short_score":
            min(short_score,5),


        "long_reasons":
            long_reasons,


        "short_reasons":
            short_reasons

    }