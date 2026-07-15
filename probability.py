# ============================================================
# MEMEHUNTER AI V2
# PROBABILITY ENGINE V10
# RSI + EMA + FUNDING + OI
# PUMP CONTEXT + WHALE + EXHAUSTION
# ============================================================


from config import MIN_SIGNAL_SCORE



def calculate_probability(indicators, market_data=None):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    # ========================================================
    # RSI
    # ========================================================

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



    # ========================================================
    # EMA TREND
    # ========================================================

    trend = indicators.get(
        "ema_trend"
    )


    if trend == "BULLISH":

        long_score += 15

        long_reasons.append(
            "Bullish EMA"
        )


    elif trend == "BEARISH":

        short_score += 15

        short_reasons.append(
            "Bearish EMA"
        )



    # ========================================================
    # VOLUME
    # ========================================================

    if indicators.get(
        "volume_spike",
        False
    ):


        long_score += 15

        short_score += 15


        long_reasons.append(
            "Volume Spike"
        )


        short_reasons.append(
            "Volume Spike"
        )



    # ========================================================
    # FUNDING
    # ========================================================

    if market_data:


        funding = market_data.get(
            "funding"
        )


        if funding is not None:


            if funding < 0:


                long_score += 20


                long_reasons.append(
                    "Negative Funding Crowd"
                )



            elif funding > 0:


                short_score += 20


                short_reasons.append(
                    "Positive Funding Crowd"
                )



    # ========================================================
    # OPEN INTEREST
    # ========================================================

    if market_data:


        oi_change = market_data.get(
            "oi_change"
        )


        if oi_change and oi_change > 0:


            long_score += 15

            short_score += 15


            long_reasons.append(
                "OI Increasing"
            )


            short_reasons.append(
                "OI Increasing"
            )



    # ========================================================
    # PUMP CONTEXT
    # ========================================================

    pump_score = indicators.get(
        "pump_score",
        0
    )


    if pump_score > 0:


        short_score += pump_score


        short_reasons.append(
            "Strong Pump Context"
        )



    # ========================================================
    # DUMP CONTEXT
    # ========================================================

    dump_score = indicators.get(
        "dump_score",
        0
    )


    if dump_score > 0:


        long_score += dump_score


        long_reasons.append(
            "Strong Dump Context"
        )



    # ========================================================
    # WHALE PRESSURE
    # ========================================================

    if market_data:


        whale = market_data.get(
            "whale"
        )


        if whale:


            whale_side = whale.get(
                "side"
            )


            whale_score = whale.get(
                "score",
                0
            )


            whale_reasons = whale.get(
                "reasons",
                []
            )



            if whale_side == "SELL":


                short_score += whale_score


                short_reasons.extend(
                    whale_reasons
                )



            elif whale_side == "BUY":


                long_score += whale_score


                long_reasons.extend(
                    whale_reasons
                )



    # ========================================================
    # EXHAUSTION ENGINE
    # ========================================================

    if market_data:


        exhaustion = market_data.get(
            "exhaustion"
        )


        if exhaustion:


            exhaustion_side = exhaustion.get(
                "side"
            )


            exhaustion_score = exhaustion.get(
                "score",
                0
            )


            exhaustion_reasons = exhaustion.get(
                "reasons",
                []
            )



            if exhaustion_side == "SHORT":


                short_score += exhaustion_score


                short_reasons.extend(
                    exhaustion_reasons
                )



            elif exhaustion_side == "LONG":


                long_score += exhaustion_score


                long_reasons.extend(
                    exhaustion_reasons
                )



    # ========================================================
    # MULTI FACTOR BOOSTER
    # ========================================================


    if len(short_reasons) >= 3:


        short_score += 15


        short_reasons.append(
            "Multi Factor Short Setup"
        )



    if len(long_reasons) >= 3:


        long_score += 15


        long_reasons.append(
            "Multi Factor Long Setup"
        )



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


    long_score = probability.get(
        "long_probability",
        0
    )


    short_score = probability.get(
        "short_probability",
        0
    )



    if (

        long_score >= MIN_SIGNAL_SCORE

        and

        long_score > short_score

    ):


        return "LONG"



    elif (

        short_score >= MIN_SIGNAL_SCORE

        and

        short_score > long_score

    ):


        return "SHORT"



    return "NO SIGNAL"