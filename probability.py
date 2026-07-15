# ============================================================
# MEMEHUNTER AI V2
# PROBABILITY ENGINE V3
# Funding + OI + Exhaustion + Whale Pressure
# ============================================================


from config import MIN_SIGNAL_SCORE


from exhaustion import detect_pump_exhaustion


from whale import analyze_whale_pressure





def calculate_probability(
        indicators,
        market_data=None
):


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







    if market_data:



        # ========================
        # Funding
        # ========================


        funding = market_data.get(
            "funding"
        )


        if funding is not None:



            if funding < 0:


                long_score += 15


                long_reasons.append(
                    "Negative Funding Crowd"
                )



            elif funding > 0:


                short_score += 15


                short_reasons.append(
                    "Positive Funding Crowd"
                )





        # ========================
        # Open Interest
        # ========================


        oi_change = market_data.get(
            "oi_change"
        )



        if oi_change and oi_change > 0:


            long_score += 10

            short_score += 10



            long_reasons.append(
                "OI Increasing"
            )


            short_reasons.append(
                "OI Increasing"
            )







        # ========================
        # Pump Exhaustion
        # ========================


        df = market_data.get(
            "df"
        )



        if df is not None:



            exhaustion = detect_pump_exhaustion(
                df
            )


            score = exhaustion.get(
                "score",
                0
            )



            if score > 0:


                short_score += score


                short_reasons.extend(

                    exhaustion.get(
                        "reasons",
                        []
                    )

                )







            # ====================
            # Whale Pressure
            # ====================


            whale = analyze_whale_pressure(
                df
            )


            whale_score = whale.get(
                "score",
                0
            )


            side = whale.get(
                "side"
            )



            if side == "LONG":


                long_score += whale_score


                long_reasons.extend(

                    whale.get(
                        "reasons",
                        []
                    )

                )



            elif side == "SHORT":


                short_score += whale_score


                short_reasons.extend(

                    whale.get(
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