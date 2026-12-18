# ============================================================
# MEMEHUNTER V8.4
# Derivatives Engine
#
# Calibrated
#
# OI        = 15
# Volume    = 10
# Funding   = 5
#
# Total     = 30
#
# Fix:
# - Direction aware OI
# - Harder volume scoring
# - Funding normalization
#
# ============================================================


def clamp(
        value,
        minimum,
        maximum
):

    return max(
        minimum,
        min(value, maximum)
    )



# ============================================================
# SCORE
# ============================================================


def score_oi(
        oi_change,
        oi_momentum
):


    oi_change=float(
        oi_change
    )

    oi_momentum=float(
        oi_momentum
    )


    strength = (

        oi_change * 2

        +

        oi_momentum * 1

    )


    return round(

        clamp(
            abs(strength),
            0,
            15
        ),

        2

    )





def score_volume(

        volume_ratio,

        acceleration

):


    volume_ratio=float(
        volume_ratio
    )

    acceleration=float(
        acceleration
    )



    score=0



    if volume_ratio >= 3:

        score += 8


    elif volume_ratio >= 2:

        score += 6


    elif volume_ratio >= 1.5:

        score += 4


    elif volume_ratio >= 1.2:

        score += 2



    if acceleration > 10:

        score += 2



    return round(

        clamp(
            score,
            0,
            10
        ),

        2

    )





def score_funding(
        funding
):


    funding=float(
        funding
    )


    value=abs(
        funding
    )



    if value >= 0.001:

        return 5


    if value >= 0.0005:

        return 3


    if value >= 0.0002:

        return 1


    return 0





# ============================================================
# VOTES
# ============================================================


def create_vote(

        module,

        direction,

        strength,

        weight

):


    return {


        "module":module,


        "direction":direction,


        "strength":round(

            clamp(
                strength,
                0,
                10
            ),

            2

        ),


        "weight":weight

    }





def vote_oi(

        oi_change,

        oi_momentum

):


    value=(

        float(oi_change)

        +

        float(oi_momentum)

    )


    strength=abs(value)*2



    if value > 0:

        direction="LONG"


    elif value < 0:

        direction="SHORT"


    else:

        direction="NEUTRAL"



    return create_vote(

        "OI",

        direction,

        strength,

        15

    )





def vote_volume(

        volume_ratio,

        acceleration

):


    value=float(
        volume_ratio
    )


    if acceleration > 0:

        direction="LONG"


    elif acceleration < 0:

        direction="SHORT"


    else:

        direction="NEUTRAL"



    return create_vote(

        "Volume",

        direction,

        abs(value-1)*5,

        10

    )





def vote_funding(

        funding

):


    funding=float(
        funding
    )



    if funding < 0:

        direction="LONG"


    elif funding > 0:

        direction="SHORT"


    else:

        direction="NEUTRAL"



    return create_vote(

        "Funding",

        direction,

        abs(funding)*5000,

        5

    )





# ============================================================
# MAIN
# ============================================================


def calculate_derivatives_score(

        oi_change,

        oi_momentum,

        volume_ratio,

        acceleration,

        funding

):


    oi_score=score_oi(

        oi_change,

        oi_momentum

    )


    volume_score=score_volume(

        volume_ratio,

        acceleration

    )


    funding_score=score_funding(

        funding

    )



    total=clamp(

        oi_score
        +
        volume_score
        +
        funding_score,

        0,

        30

    )



    return {


        "score":round(
            total,
            2
        ),


        "max":30,


        "details":{


            "oi":oi_score,


            "volume":volume_score,


            "funding":funding_score


        },


        "votes":[


            vote_oi(
                oi_change,
                oi_momentum
            ),


            vote_volume(
                volume_ratio,
                acceleration
            ),


            vote_funding(
                funding
            )


        ]

    }