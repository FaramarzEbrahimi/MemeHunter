# ============================================================
# MEMEHUNTER V7
# FINAL SCORE ENGINE
# Weighted AI Decision
# ============================================================


def calculate_final_score(
        reversal,
        liquidity,
        derivatives,
        technical
):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []



    # ========================================================
    # REVERSAL MOMENTUM
    # 50%
    # ========================================================


    long_score += (
        reversal.get(
            "long_score",
            0
        )
    )


    short_score += (
        reversal.get(
            "short_score",
            0
        )
    )


    long_reasons += reversal.get(
        "long_reasons",
        []
    )


    short_reasons += reversal.get(
        "short_reasons",
        []

    )



    # ========================================================
    # LIQUIDITY ENGINE
    # 35%
    # ========================================================


    long_score += int(
        liquidity.get(
            "long_score",
            0
        )
        *
        0.7
    )


    short_score += int(
        liquidity.get(
            "short_score",
            0
        )
        *
        0.7
    )


    long_reasons += liquidity.get(
        "long_reasons",
        []
    )


    short_reasons += liquidity.get(
        "short_reasons",
        []

    )



    # ========================================================
    # DERIVATIVES
    # 10%
    # ========================================================


    long_score += int(
        derivatives.get(
            "long_score",
            0
        )
        *
        0.2
    )


    short_score += int(
        derivatives.get(
            "short_score",
            0
        )
        *
        0.2
    )



    long_reasons += derivatives.get(
        "long_reasons",
        []
    )


    short_reasons += derivatives.get(
        "short_reasons",
        []

    )



    # ========================================================
    # TECHNICAL
    # 5%
    # ========================================================


    long_score += int(
        technical.get(
            "long_score",
            0
        )
        *
        0.1
    )


    short_score += int(
        technical.get(
            "short_score",
            0
        )
        *
        0.1
    )



    long_score = min(
        long_score,
        100
    )


    short_score = min(
        short_score,
        100
    )



    if long_score > short_score:

        return {

            "signal":"LONG",

            "score":long_score,

            "long_score":long_score,

            "short_score":short_score,

            "reasons":long_reasons

        }



    else:

        return {

            "signal":"SHORT",

            "score":short_score,

            "long_score":long_score,

            "short_score":short_score,

            "reasons":short_reasons

        }