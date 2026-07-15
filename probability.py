# ============================================================
# MEMEHUNTER AI V2
# PROBABILITY ENGINE V11
# + BTC MARKET FILTER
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


        long_score += 10

        short_score += 10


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
    # PUMP / DUMP CONTEXT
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
    # WHALE
    # ========================================================


    if market_data:


        whale = market_data.get(
            "whale"
        )


        if whale:


            side = whale.get(
                "side"
            )


            score = whale.get(
                "score",
                0
            )


            reasons = whale.get(
                "reasons",
                []
            )


            if side == "SELL":


                short_score += score


                short_reasons.extend(
                    reasons
                )


            elif side == "BUY":


                long_score += score


                long_reasons.extend(
                    reasons
                )



    # ========================================================
    # EXHAUSTION
    # ========================================================


    if market_data:


        exhaustion = market_data.get(
            "exhaustion"
        )


        if exhaustion:


            side = exhaustion.get(
                "side"
            )


            score = exhaustion.get(
                "score",
                0
            )


            reasons = exhaustion.get(
                "reasons",
                []
            )


            if side == "SHORT":


                short_score += score


                short_reasons.extend(
                    reasons
                )


            elif side == "LONG":


                long_score += score


                long_reasons.extend(
                    reasons
                )



    # ========================================================
    # BTC MARKET FILTER
    # ========================================================


    if market_data:


        btc = market_data.get(
            "btc"
        )


        if btc:


            btc_market = btc.get(
                "market"
            )



            if btc_market == "BEARISH":


                long_score -= 15


                short_score += 10


                short_reasons.append(
                    "BTC Bearish Filter"
                )



            elif btc_market == "BULLISH":


                long_score += 10


                short_score -= 10


                long_reasons.append(
                    "BTC Bullish Filter"
                )



    # ========================================================
    # MULTI FACTOR
    # ========================================================


    if len(short_reasons) >= 3:


        short_score += 10


        short_reasons.append(
            "Multi Factor Short Setup"
        )



    if len(long_reasons) >= 3:


        long_score += 10


        long_reasons.append(
            "Multi Factor Long Setup"
        )



    return {


        "long_probability": max(
            0,
            min(long_score,95)
        ),


        "short_probability": max(
            0,
            min(short_score,95)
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



    if long_score >= MIN_SIGNAL_SCORE and long_score > short_score:


        return "LONG"



    if short_score >= MIN_SIGNAL_SCORE and short_score > long_score:


        return "SHORT"



    return "NO SIGNAL"