# ============================================================
# MEMEHUNTER AI V2
# ADVANCED PROBABILITY ENGINE
# ============================================================

from config import MIN_SIGNAL_SCORE



def calculate_probability(indicators, market_data=None):


    long_score = 0

    short_score = 0


    long_reasons = []

    short_reasons = []



    # ============================
    # RSI
    # ============================

    rsi = indicators.get(
        "rsi",
        50
    )


    if rsi < 30:

        long_score += 20

        long_reasons.append(
            "RSI Oversold"
        )


    elif rsi > 70:

        short_score += 20

        short_reasons.append(
            "RSI Overbought"
        )



    # ============================
    # EMA TREND
    # ============================

    trend = indicators.get(
        "ema_trend"
    )


    if trend == "BULLISH":

        long_score += 20

        long_reasons.append(
            "Bullish EMA"
        )


    elif trend == "BEARISH":

        short_score += 20

        short_reasons.append(
            "Bearish EMA"
        )



    # ============================
    # VOLUME
    # ============================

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



    # ============================
    # FUNDING RATE
    # ============================

    if market_data:


        funding = market_data.get(
            "funding",
            0
        )


        if funding < -0.0005:


            long_score += 20

            long_reasons.append(
                "Negative Funding Crowd"
            )



        elif funding > 0.0005:


            short_score += 20

            short_reasons.append(
                "Positive Funding Crowd"
            )



    # ============================
    # OPEN INTEREST
    # ============================


        oi_change = market_data.get(
            "oi_change",
            0
        )


        if oi_change > 0:


            long_score += 10

            short_score += 10



            long_reasons.append(
                "OI Increasing"
            )


            short_reasons.append(
                "OI Increasing"
            )



    # ============================
    # FINAL
    # ============================


    return {


        "long_probability": min(
            long_score,
            100
        ),


        "short_probability": min(
            short_score,
            100
        ),


        "long_reasons": long_reasons,


        "short_reasons": short_reasons

    }




def get_signal(probability):


    long_score = probability[
        "long_probability"
    ]


    short_score = probability[
        "short_probability"
    ]



    if (

        long_score >= MIN_SIGNAL_SCORE

        and long_score > short_score

    ):

        return "LONG"



    if (

        short_score >= MIN_SIGNAL_SCORE

        and short_score > long_score

    ):

        return "SHORT"



    return "NO SIGNAL"