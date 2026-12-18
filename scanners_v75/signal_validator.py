# ============================================================
# MEMEHUNTER V8.6
# SIGNAL VALIDATOR
# ============================================================


def validate_signal(trade):

    if not trade:
        return False


    direction = trade.get(
        "direction",
        "UNKNOWN"
    )


    confidence = float(
        trade.get(
            "direction_confidence",
            0
        )
        or 0
    )


    hunter_score = float(
        trade.get(
            "hunter_score",
            0
        )
        or 0
    )


    market_score = float(
        trade.get(
            "market_score",
            0
        )
        or 0
    )


    derivatives_score = float(
        trade.get(
            "derivatives_score",
            0
        )
        or 0
    )



    # =====================================================
    # DIRECTION
    # =====================================================

    if direction not in (
        "LONG",
        "SHORT"
    ):
        return False



    # =====================================================
    # HARD FILTERS
    # =====================================================

    if confidence < 70:
        return False


    if hunter_score < 65:
        return False


    if market_score < 20:
        return False


    if derivatives_score < 5:
        return False



    return True





# ============================================================
# SIGNAL QUALITY BUILDER
# ============================================================


def calculate_signal_quality(
        hunter_score,
        confidence,
        market_score=0,
        derivatives_score=0
):


    hunter_score = float(
        hunter_score or 0
    )

    confidence = float(
        confidence or 0
    )

    market_score = float(
        market_score or 0
    )

    derivatives_score = float(
        derivatives_score or 0
    )



    # =====================================================
    # FINAL QUALITY SCORE
    # =====================================================

    quality_score = (

        hunter_score * 0.50

        +

        confidence * 0.25

        +

        market_score * 0.15

        +

        derivatives_score * 0.10

    )



    # =====================================================
    # QUALITY LEVEL
    # =====================================================

    if quality_score >= 90:

        return "A+"


    elif quality_score >= 80:

        return "A"


    elif quality_score >= 70:

        return "B"


    elif quality_score >= 60:

        return "C"


    else:

        return "D"