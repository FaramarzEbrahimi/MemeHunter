# ============================================================
# MEMEHUNTER AI V6.5
# MEME DISCOVERY SCORE ENGINE
# PUMP / DUMP HUNTER
# ============================================================


def calculate_meme_score(
        candidate,
        momentum,
        volume_data=None,
        oi_change=None,
        whale=None
):


    score = 0

    reasons = []



    # ========================================================
    # MARKET MOVEMENT
    # ========================================================

    change = candidate.get(
        "change",
        0
    )


    market_type = candidate.get(
        "type",
        ""
    )



    # -----------------------------
    # PUMP COIN
    # -----------------------------

    if market_type == "PUMP":


        if change >= 50:

            score += 25

            reasons.append(
                "Extreme Pump"
            )


        elif change >= 25:

            score += 20

            reasons.append(
                "Strong Pump"
            )


        elif change >= 10:

            score += 10

            reasons.append(
                "Active Pump"
            )



    # -----------------------------
    # DUMP COIN
    # -----------------------------

    elif market_type == "DUMP":


        if change <= -50:

            score += 25

            reasons.append(
                "Extreme Dump"
            )


        elif change <= -25:

            score += 20

            reasons.append(
                "Heavy Dump"
            )


        elif change <= -10:

            score += 10

            reasons.append(
                "Active Dump"
            )




    # ========================================================
    # MOMENTUM
    # ========================================================


    if momentum:


        status = momentum.get(
            "status"
        )



        if status == "STRONG":

            score += 20

            reasons.append(
                "Strong Momentum"
            )



        elif status == "ACTIVE":

            score += 10

            reasons.append(
                "Active Momentum"
            )



        elif status == "DUMP":


            score += 15

            reasons.append(
                "Heavy Selling Pressure"
            )




    # ========================================================
    # OPEN INTEREST
    # ========================================================


    if oi_change is not None:


        if oi_change >= 10:


            score += 15

            reasons.append(
                "OI Expansion"
            )


        elif oi_change <= -10:


            score += 10

            reasons.append(
                "OI Flush"
            )




    # ========================================================
    # WHALE ACTIVITY
    # ========================================================


    if whale:


        whale_score = whale.get(
            "score",
            0
        )


        score += whale_score



        if whale_score > 0:


            reasons.append(
                whale.get(
                    "side",
                    "Whale Activity"
                )
            )




    # ========================================================
    # VOLUME
    # ========================================================


    if volume_data:


        ratio = volume_data.get(
            "volume_ratio",
            0
        )



        if ratio >= 3:


            score += 15

            reasons.append(
                "Volume Explosion"
            )


        elif ratio >= 2:


            score += 8

            reasons.append(
                "Volume Increase"
            )




    # ========================================================
    # LIMIT
    # ========================================================


    score = min(
        score,
        100
    )



    # ========================================================
    # CATEGORY
    # ========================================================


    if score >= 80:


        category = "HOT MEME"



    elif score >= 65:


        category = "WATCHLIST"



    else:


        category = "LOW QUALITY"





    return {


        "score": score,


        "category": category,


        "reasons": reasons


    }