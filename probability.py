# ============================================================
# MEMEHUNTER AI V2
# PROBABILITY ENGINE V6
# SMART WEIGHT SCORING
# ============================================================


from config import MIN_SIGNAL_SCORE



def calculate_probability(indicators, market_data=None):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    # --------------------------------------------------------
    # RSI
    # --------------------------------------------------------

    rsi = indicators.get("rsi", 50)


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



    # --------------------------------------------------------
    # EMA TREND
    # --------------------------------------------------------

    trend = indicators.get("ema_trend")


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



    # --------------------------------------------------------
    # Volume
    # --------------------------------------------------------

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



    # --------------------------------------------------------
    # FUNDING
    # --------------------------------------------------------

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



    # --------------------------------------------------------
    # OI
    # --------------------------------------------------------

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



    # --------------------------------------------------------
    # PUMP EXHAUSTION
    # --------------------------------------------------------

    if indicators.get(
        "pump_exhaustion",
        False
    ):


        short_score += 15


        short_reasons.append(
            "Strong Pump Exhaustion"
        )



    # --------------------------------------------------------
    # WHALE PRESSURE
    # --------------------------------------------------------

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



            if side == "BUY":


                long_score += score


                long_reasons.extend(
                    whale.get(
                        "reasons",
                        []
                    )
                )


            elif side == "SELL":


                short_score += score


                short_reasons.extend(
                    whale.get(
                        "reasons",
                        []
                    )
                )



    # --------------------------------------------------------
    # LIQUIDATION
    # --------------------------------------------------------

    if market_data:


        liquidation = market_data.get(
            "liquidation"
        )


        if liquidation:


            score = liquidation.get(
                "score",
                0
            )


            side = liquidation.get(
                "side"
            )


            if side == "LONG":

                long_score += score

                long_reasons.extend(
                    liquidation.get(
                        "reasons",
                        []
                    )
                )


            elif side == "SHORT":

                short_score += score

                short_reasons.extend(
                    liquidation.get(
                        "reasons",
                        []
                    )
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


    long_score = probability[
        "long_probability"
    ]


    short_score = probability[
        "short_probability"
    ]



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