# ============================================================
# MEMEHUNTER AI V3
# SMART PROBABILITY ENGINE V5
# PUMP / DUMP REVERSAL MODEL
# ============================================================


def calculate_probability(indicators, market_data=None):

    market_data = market_data or {}

    long_score = 0
    short_score = 0

    long_reasons = []
    short_reasons = []


    # ============================
    # MARKET DATA
    # ============================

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

    exhaustion = market_data.get(
        "exhaustion",
        {}
    )


    # ============================
    # RSI
    # ============================

    rsi = indicators.get(
        "rsi",
        50
    )


    if rsi >= 75:

        short_score += 20

        short_reasons.append(
            "Extreme RSI Overbought"
        )


    elif rsi >= 65:

        short_score += 10

        short_reasons.append(
            "RSI Overbought"
        )


    elif rsi <= 25:

        long_score += 20

        long_reasons.append(
            "Extreme RSI Oversold"
        )


    elif rsi <= 35:

        long_score += 10

        long_reasons.append(
            "RSI Oversold"
        )



    # ============================
    # EMA TREND
    # ============================

    trend = indicators.get(
        "ema_trend",
        ""
    )


    if trend == "BULLISH":

        long_score += 15

        long_reasons.append(
            "Bullish Trend"
        )


    elif trend == "BEARISH":

        short_score += 15

        short_reasons.append(
            "Bearish Trend"
        )



    # ============================
    # FUNDING
    # ============================

    if funding > 0:

        short_score += 15

        short_reasons.append(
            "Long Crowd Overloaded"
        )


    elif funding < 0:

        long_score += 15

        long_reasons.append(
            "Short Crowd Overloaded"
        )



    # ============================
    # OPEN INTEREST
    # ============================

    if oi_change > 0:


        if market_type == "PUMP":

            short_score += 15

            short_reasons.append(
                "Late Longs Trapped"
            )


        elif market_type == "DUMP":

            long_score += 15

            long_reasons.append(
                "Shorts Exhaustion"
            )


        else:

            long_score += 5
            short_score += 5


            long_reasons.append(
                "OI Rising"
            )

            short_reasons.append(
                "OI Rising"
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
            "Volume Expansion"
        )

        short_reasons.append(
            "Volume Expansion"
        )



    # ============================
    # EXHAUSTION
    # ============================


    if exhaustion.get(
        "pump_exhaustion",
        False
    ):

        short_score += 25

        short_reasons.append(
            "Pump Exhaustion"
        )



    if exhaustion.get(
        "dump_capitulation",
        False
    ):

        long_score += 25

        long_reasons.append(
            "Dump Capitulation"
        )



    # ============================
    # PUMP / DUMP CONTEXT
    # ============================


    if market_type == "PUMP":


        if change >= 200:

            short_score += 30

            short_reasons.append(
                "Extreme Pump Reversal"
            )


        elif change >= 100:

            short_score += 25

            short_reasons.append(
                "Huge Pump"
            )


        elif change >= 50:

            short_score += 15

            short_reasons.append(
                "Strong Pump"
            )


        elif change >= 20:

            short_score += 10

            short_reasons.append(
                "Pump Context"
            )



    elif market_type == "DUMP":


        if change <= -50:

            long_score += 30

            long_reasons.append(
                "Extreme Dump Recovery"
            )


        elif change <= -25:

            long_score += 20

            long_reasons.append(
                "Strong Dump"
            )


        elif change <= -10:

            long_score += 10

            long_reasons.append(
                "Dump Context"
            )



    # ============================
    # LIMIT
    # ============================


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




def get_signal(probability):


    long_p = probability["long_probability"]

    short_p = probability["short_probability"]


    if long_p > short_p:

        return "LONG"


    elif short_p > long_p:

        return "SHORT"


    return "WAIT"