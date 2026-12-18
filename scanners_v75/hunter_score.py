# ============================================================
# MEMEHUNTER V8.9
# HUNTER SCORE ENGINE
#
# Market Structure 55%
# Derivatives      25%
# Exhaustion       20%
#
# FIX:
# - NO_REVERSAL bug fixed
# - Exhaustion only active on real reversal
# - Direction preserved from market engine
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
# VOTE NORMALIZER
# ============================================================


def calculate_vote_score(
        votes,
        max_weight
):


    if not votes:

        return 0



    raw = 0



    for vote in votes:


        try:

            strength = float(
                vote.get(
                    "strength",
                    0
                )
            )


            weight = float(
                vote.get(
                    "weight",
                    0
                )
            )


        except:

            continue



        raw += strength * weight



    if max_weight <= 0:

        return 0



    score = (

        raw /

        (max_weight * 10)

    ) * 100



    return clamp(

        score,

        0,

        100

    )





# ============================================================
# EXHAUSTION SCORE
# ============================================================


def calculate_exhaustion_score(

        market_structure

):


    setup = str(

        market_structure.get(

            "setup",

            ""

        )

    )



    # فقط reversal واقعی

    if setup in (

        "PUMP_EXHAUSTION_REVERSAL",

        "DUMP_EXHAUSTION_REVERSAL"

    ):

        return 100



    return 0





# ============================================================
# MAIN ENGINE
# ============================================================


def calculate_hunter_score(

        market_structure,

        derivatives,

        exhaustion=None

):


    if not isinstance(
            market_structure,
            dict
    ):

        market_structure = {}



    if not isinstance(
            derivatives,
            dict
    ):

        derivatives = {}





    # ========================================================
    # MARKET STRUCTURE
    # ========================================================


    market_raw = float(

        market_structure.get(

            "score",

            0

        )

        or 0

    )



    market_score = (

        market_raw /

        70

    ) * 55



    market_score = clamp(

        market_score,

        0,

        55

    )





    # ========================================================
    # DERIVATIVES
    # ========================================================


    derivative_raw = calculate_vote_score(

        derivatives.get(

            "votes",

            []

        ),

        30

    )



    derivative_score = (

        derivative_raw /

        100

    ) * 25



    derivative_score = clamp(

        derivative_score,

        0,

        25

    )





    # ========================================================
    # EXHAUSTION
    # ========================================================


    exhaustion_raw = calculate_exhaustion_score(

        market_structure

    )



    exhaustion_score = (

        exhaustion_raw /

        100

    ) * 20



    exhaustion_score = clamp(

        exhaustion_score,

        0,

        20

    )





    # ========================================================
    # FINAL SCORE
    # ========================================================


    total = (

        market_score

        +

        derivative_score

        +

        exhaustion_score

    )



    total = clamp(

        total,

        0,

        100

    )





    return {


        "total_score":

            round(

                total,

                2

            ),



        "direction":

            market_structure.get(

                "direction",

                "NEUTRAL"

            ),



        "setup":

            market_structure.get(

                "setup",

                ""

            ),



        "reason":

            market_structure.get(

                "reason",

                []

            ),



        "market_structure":

        {

            "score":

                round(

                    market_score,

                    2

                ),

            "max":

                55

        },



        "derivatives":

        {

            "score":

                round(

                    derivative_score,

                    2

                ),

            "max":

                25

        },



        "exhaustion":

        {

            "score":

                round(

                    exhaustion_score,

                    2

                ),

            "max":

                20

        },



        "breakdown":

        {

            "market_structure":

                round(

                    market_score,

                    2

                ),


            "derivatives":

                round(

                    derivative_score,

                    2

                ),


            "exhaustion":

                round(

                    exhaustion_score,

                    2

                )

        }

    }


# ============================================================
# END
# ============================================================