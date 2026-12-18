# ============================================================
# MEMEHUNTER V7
# LIQUIDITY ENGINE V2
#
# Detect:
# - Pump liquidity exhaustion
# - Dump liquidity exhaustion
# - Volume pressure
# - Candle selling/buying pressure
#
# Weight: 25
# ============================================================


def calculate_liquidity_score(
        symbol,
        momentum,
        klines=None,
        volume_data=None
):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []


    # ========================================================
    # MOMENTUM CONTEXT
    # ========================================================

    change_24h = momentum.get(
        "24h",
        0
    )

    change_1h = momentum.get(
        "1h",
        0
    )

    change_15m = momentum.get(
        "15m",
        0
    )

    change_5m = momentum.get(
        "5m",
        0
    )



    # ========================================================
    # VOLUME ANALYSIS
    # ========================================================


    volume_spike = False


    if volume_data:

        current_volume = volume_data.get(
            "current",
            0
        )

        avg_volume = volume_data.get(
            "average",
            0
        )


        if avg_volume > 0:

            if current_volume > avg_volume * 1.8:

                volume_spike = True



    # ========================================================
    # CANDLE PRESSURE
    # ========================================================


    sell_pressure = False
    buy_pressure = False



    if klines and len(klines) >= 5:


        closes = []


        for candle in klines[-5:]:

            closes.append(
                float(candle[4])
            )


        down = 0
        up = 0


        for i in range(1,len(closes)):


            if closes[i] < closes[i-1]:

                down += 1


            elif closes[i] > closes[i-1]:

                up += 1



        if down >= 3:

            sell_pressure = True


        if up >= 3:

            buy_pressure = True



    # ========================================================
    # SHORT HUNT
    # Pump exhaustion
    # ========================================================


    if change_24h >= 40:

        short_score += 10

        short_reasons.append(
            "Extreme Pump Liquidity"
        )


    elif change_24h >= 25:

        short_score += 7

        short_reasons.append(
            "Strong Pump Liquidity"
        )


    elif change_24h >= 15:

        short_score += 4

        short_reasons.append(
            "Pump Zone"
        )



    if change_1h > 15:

        short_score += 5

        short_reasons.append(
            "1h Liquidity Expansion"
        )



    if change_15m < 0:

        short_score += 4

        short_reasons.append(
            "15m Liquidity Weakness"
        )



    if change_5m < 0:

        short_score += 4

        short_reasons.append(
            "5m Liquidity Trigger"
        )



    if sell_pressure:

        short_score += 3

        short_reasons.append(
            "Selling Pressure"
        )



    if volume_spike:

        short_score += 3

        short_reasons.append(
            "Volume Spike"
        )



    # ========================================================
    # LONG HUNT
    # Dump exhaustion
    # ========================================================


    if change_24h <= -40:

        long_score += 10

        long_reasons.append(
            "Extreme Dump Liquidity"
        )


    elif change_24h <= -25:

        long_score += 7

        long_reasons.append(
            "Strong Dump Liquidity"
        )


    elif change_24h <= -15:

        long_score += 4

        long_reasons.append(
            "Dump Zone"
        )



    if change_1h > 0 and change_24h < 0:

        long_score += 5

        long_reasons.append(
            "Recovery Liquidity"
        )



    if change_15m > 0:

        long_score += 4

        long_reasons.append(
            "15m Recovery"
        )



    if change_5m > 0:

        long_score += 4

        long_reasons.append(
            "5m Recovery Trigger"
        )



    if buy_pressure:

        long_score += 3

        long_reasons.append(
            "Buying Pressure"
        )



    if volume_spike:

        long_score += 3

        long_reasons.append(
            "Volume Spike"
        )



    return {


        "long_score":
            min(long_score,25),


        "short_score":
            min(short_score,25),


        "long_reasons":
            long_reasons,


        "short_reasons":
            short_reasons

    }