# ============================================================
# MEMEHUNTER V8.11
# EARLY REVERSAL ENGINE
#
# Detect early LONG / SHORT reversal
# Additional layer only
#
# ============================================================


def safe_float(value):

    try:
        return float(value or 0)

    except:

        return 0



# ============================================================
# SHORT EARLY ENGINE
# ============================================================


def calculate_short_early(data):


    score = 0

    reasons = []


    momentum = data.get(
        "momentum",
        {}
    )


    volume = data.get(
        "volume",
        {}
    )


    m24 = safe_float(
        momentum.get(
            "24h",
            0
        )
    )

    m15 = safe_float(
        momentum.get(
            "15m",
            0
        )
    )

    m5 = safe_float(
        momentum.get(
            "5m",
            0
        )
    )

    m1 = safe_float(
        momentum.get(
            "1m",
            0
        )
    )


    oi = safe_float(
        data.get(
            "oi_change",
            0
        )
    )


    funding = safe_float(
        data.get(
            "funding",
            0
        )
    )


    volume_ratio = safe_float(
        volume.get(
            "volume_ratio",
            0
        )
    )



    # Pump exhaustion

    if m24 >= 15:

        score += 25

        reasons.append(
            "24H Strong Pump Exhaustion"
        )



    elif m24 >= 10:

        score += 15

        reasons.append(
            "24H Pump Exhaustion"
        )



    # 15M weakness

    if m15 < 0:

        score += 15

        reasons.append(
            "15M Weakness"
        )



    # 5M reversal

    if m5 < 0:

        score += 20

        reasons.append(
            "5M Bearish Reversal"
        )



    # 1M trigger

    if m1 < 0:

        score += 15

        reasons.append(
            "1M Momentum Flip"
        )



    # Volume loss

    if volume_ratio < 1:

        score += 10

        reasons.append(
            "Volume Weakness"
        )



    # OI trap

    if oi > 0 and m5 < 0:

        score += 15

        reasons.append(
            "OI Rising + Price Weak"
        )



    # Long crowding

    if funding > 0.0003:

        score += 5

        reasons.append(
            "Positive Funding"
        )



    return {

        "direction": "SHORT",

        "score": min(
            score,
            100
        ),

        "reasons": reasons

    }




# ============================================================
# LONG EARLY ENGINE
# ============================================================


def calculate_long_early(data):


    score = 0

    reasons = []


    momentum = data.get(
        "momentum",
        {}
    )


    volume = data.get(
        "volume",
        {}
    )


    m24 = safe_float(
        momentum.get(
            "24h",
            0
        )
    )

    m15 = safe_float(
        momentum.get(
            "15m",
            0
        )
    )

    m5 = safe_float(
        momentum.get(
            "5m",
            0
        )
    )

    m1 = safe_float(
        momentum.get(
            "1m",
            0
        )
    )


    oi = safe_float(
        data.get(
            "oi_change",
            0
        )
    )


    funding = safe_float(
        data.get(
            "funding",
            0
        )
    )


    volume_ratio = safe_float(
        volume.get(
            "volume_ratio",
            0
        )
    )



    # Need real dump first

    if m24 <= -15:

        score += 25

        reasons.append(
            "24H Strong Dump Exhaustion"
        )


    elif m24 <= -10:

        score += 15

        reasons.append(
            "24H Dump Exhaustion"
        )


    else:

        # بدون Dump اجازه LONG قوی نمی‌دهیم

        return {

            "direction": "LONG",

            "score": 0,

            "reasons": []

        }



    # 15M recovery

    if m15 > 0:

        score += 15

        reasons.append(
            "15M Recovery"
        )



    # 5M reversal

    if m5 > 0:

        score += 20

        reasons.append(
            "5M Bullish Reversal"
        )



    # 1M trigger

    if m1 > 0:

        score += 10

        reasons.append(
            "1M Momentum Flip"
        )



    # Volume

    if volume_ratio > 1:

        score += 10

        reasons.append(
            "Volume Recovery"
        )



    # OI

    if oi > 0:

        score += 10

        reasons.append(
            "OI Increasing"
        )



    # Funding

    if funding < -0.0003:

        score += 5

        reasons.append(
            "Negative Funding"
        )



    return {

        "direction": "LONG",

        "score": min(
            score,
            100
        ),

        "reasons": reasons

    }




# ============================================================
# MAIN
# ============================================================


def calculate_early_reversal(data):


    short = calculate_short_early(
        data
    )


    long = calculate_long_early(
        data
    )



    # اولویت SHORT در شرایط Pump

    if short["score"] >= 70:

        result = short


    elif long["score"] >= short["score"]:

        result = long


    else:

        result = short



    if result["score"] < 70:


        return {

            "signal": False,

            "score": result["score"],

            "direction": "NONE",

            "reasons": result["reasons"]

        }



    return {

        "signal": True,

        "signal_type": "EARLY",

        "direction": result["direction"],

        "early_score": result["score"],

        "reasons": result["reasons"]

    }



# ============================================================
# END
# ============================================================