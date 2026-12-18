# ============================================================
# MEMEHUNTER AI V6.3
# ADVANCED AI SCORE ENGINE
# MARKET CONTEXT + REVERSAL MODEL
# ============================================================


def calculate_ai_score(
    probability,
    confirmation,
    context=0,
    reversal=0
):


    score = (

        probability * 0.35

        +

        confirmation * 0.30

        +

        context * 0.20

        +

        reversal * 0.15

    )


    if score > 100:
        score = 100


    if score < 0:
        score = 0


    return int(score)



def get_ai_status(score):


    if score >= 85:

        return "🔥 SNIPER SETUP"



    elif score >= 70:

        return "⚡ HIGH QUALITY"



    elif score >= 55:

        return "👀 WATCHLIST"



    elif score >= 40:

        return "EARLY SETUP"



    else:

        return "LOW QUALITY"



# ============================================================
# BONUS ENGINE
# ============================================================


def calculate_bonus(
    reasons
):


    bonus = 0



    bullish_words = [

        "Whale Buying",
        "Short Crowd Overloaded",
        "OI Falling After Dump",
        "Momentum Shift"

    ]



    bearish_words = [

        "Whale Selling",
        "Long Crowd Overloaded",
        "OI Falling After Pump",
        "Pump Exhaustion"

    ]



    for r in reasons:


        if r in bullish_words:

            bonus += 5



        if r in bearish_words:

            bonus += 5



    if bonus > 20:

        bonus = 20



    return bonus