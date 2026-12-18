# ============================================================
# MEMEHUNTER V8.5
# EXHAUSTION ENGINE
#
# Purpose:
#
# Detect:
#   Pump Exhaustion
#   Dump Exhaustion
#
# Designed for:
# Meme coin reversal hunting
#
# Output:
#
# LONG / SHORT / NEUTRAL vote
#
# ============================================================



def clamp(
        value,
        minimum,
        maximum
):

    return max(
        minimum,
        min(
            value,
            maximum
        )
    )




# ============================================================
# VOTE CREATOR
# ============================================================


def create_vote(

        direction,

        strength,

        reason

):


    return {


        "module":

            "Exhaustion",


        "direction":

            direction,


        "strength":

            round(

                clamp(

                    strength,

                    0,

                    10

                ),

                2

            ),


        "weight":

            25,


        "reason":

            reason

    }





# ============================================================
# PUMP EXHAUSTION
# ============================================================


def check_pump_exhaustion(

        change_24h,

        change_15m,

        change_5m,

        change_1m,

        oi_change,

        volume_ratio,

        funding

):


    score = 0


    reasons = []



    # Large previous pump

    if change_24h >= 20:

        score += 3

        reasons.append(
            "Large Pump"
        )


    elif change_24h >= 10:

        score += 2



    # Momentum slowing

    if (

        change_5m < change_15m

        and

        change_1m < change_5m

    ):

        score += 3

        reasons.append(
            "Momentum Weakening"
        )



    # OI crowded

    if oi_change > 3:

        score += 2

        reasons.append(
            "High OI After Pump"
        )



    # Funding crowded long

    if funding > 0.0005:

        score += 2

        reasons.append(
            "Long Crowded Funding"
        )



    # Volume losing power

    if volume_ratio < 1:

        score += 1

        reasons.append(
            "Volume Decline"
        )



    if score >= 6:


        return create_vote(

            "SHORT",

            score,

            " | ".join(
                reasons
            )

        )



    return None






# ============================================================
# DUMP EXHAUSTION
# ============================================================


def check_dump_exhaustion(

        change_24h,

        change_15m,

        change_5m,

        change_1m,

        oi_change,

        volume_ratio,

        funding

):


    score = 0


    reasons = []



    # Large dump

    if change_24h <= -20:

        score += 3

        reasons.append(
            "Large Dump"
        )


    elif change_24h <= -10:

        score += 2



    # Selling pressure slowing

    if (

        abs(change_1m)

        <

        abs(change_5m)

        <

        abs(change_15m)

    ):

        score += 3

        reasons.append(
            "Selling Weakening"
        )



    # Short crowded

    if oi_change > 3:

        score += 2



    if funding < -0.0005:

        score += 2

        reasons.append(
            "Short Crowded Funding"
        )



    if volume_ratio < 1:

        score += 1



    if score >= 6:


        return create_vote(

            "LONG",

            score,

            " | ".join(

                reasons

            )

        )



    return None






# ============================================================
# MAIN ENGINE
# ============================================================


def calculate_exhaustion(

        momentum,

        derivatives

):


    change_24h = momentum.get(

        "24h",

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


    change_1m = momentum.get(

        "1m",

        0

    )



    oi_change = derivatives.get(

        "oi_change",

        0

    )



    volume_ratio = derivatives.get(

        "volume_ratio",

        0

    )



    funding = derivatives.get(

        "funding",

        0

    )





    votes = []



    pump = check_pump_exhaustion(

        change_24h,

        change_15m,

        change_5m,

        change_1m,

        oi_change,

        volume_ratio,

        funding

    )



    if pump:

        votes.append(

            pump

        )




    dump = check_dump_exhaustion(

        change_24h,

        change_15m,

        change_5m,

        change_1m,

        oi_change,

        volume_ratio,

        funding

    )



    if dump:

        votes.append(

            dump

        )




    return {


        "votes":

            votes,


        "exhaustion_detected":

            len(votes) > 0

    }