# ============================================================
# MEMEHUNTER V7
# DERIVATIVES AI ENGINE
#
# Funding + Open Interest + Volume Spike
# ============================================================


from api.funding import get_funding_rate
from api.open_interest import get_oi_change
from api.volume_spike import get_volume_spike



def calculate_derivatives_score(symbol):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    # ========================================================
    # FETCH DATA
    # ========================================================


    try:

        funding = get_funding_rate(symbol)

    except:

        funding = 0



    try:

        oi_change = get_oi_change(symbol)

    except:

        oi_change = 0



    try:

        volume_data = get_volume_spike(symbol)

        volume_score = volume_data.get(
            "score",
            0
        )

        volume_spike = volume_data.get(
            "spike",
            0
        )


    except:

        volume_score = 0
        volume_spike = 0



    # ========================================================
    # FUNDING ANALYSIS
    # ========================================================


    if funding >= 0.03:


        short_score += 10

        short_reasons.append(
            "Extreme Positive Funding"
        )


    elif funding >= 0.015:


        short_score += 5

        short_reasons.append(
            "Positive Funding Crowd"
        )



    elif funding <= -0.03:


        long_score += 10

        long_reasons.append(
            "Extreme Negative Funding"
        )


    elif funding <= -0.015:


        long_score += 5

        long_reasons.append(
            "Negative Funding Crowd"
        )



    # ========================================================
    # OPEN INTEREST ANALYSIS
    # ========================================================


    if oi_change >= 15:


        short_score += 10

        short_reasons.append(
            "OI Expansion"
        )


    elif oi_change >= 8:


        short_score += 5

        short_reasons.append(
            "OI Rising"
        )


    elif oi_change <= -15:


        long_score += 10

        long_reasons.append(
            "OI Capitulation"
        )



    # ========================================================
    # VOLUME SPIKE ANALYSIS
    # ========================================================


    if volume_spike >= 5:


        long_score += 10

        short_score += 10


        long_reasons.append(
            "Whale Volume Spike"
        )

        short_reasons.append(
            "Whale Volume Spike"
        )



    elif volume_spike >= 3:


        long_score += 7

        short_score += 7


        long_reasons.append(
            "Strong Volume Spike"
        )

        short_reasons.append(
            "Strong Volume Spike"
        )



    elif volume_spike >= 2:


        long_score += 4

        short_score += 4


        long_reasons.append(
            "Volume Increase"
        )

        short_reasons.append(
            "Volume Increase"
        )



    # ========================================================
    # FINAL RESULT
    # ========================================================


    return {


        "symbol":
            symbol,


        "funding":
            round(
                funding,
                6
            ),


        "oi_change":
            round(
                oi_change,
                2
            ),


        "volume_spike":
            round(
                volume_spike,
                2
            ),


        "volume_score":
            volume_score,


        "long_score":
            min(
                long_score,
                30
            ),


        "short_score":
            min(
                short_score,
                30
            ),


        "long_reasons":
            long_reasons,


        "short_reasons":
            short_reasons

    }