# ============================================================
# MEMEHUNTER V7
# FINAL ENGINE
#
# COMPLETE SIGNAL BUILDER
# ============================================================


from scanners_v7.entry_engine import (
    calculate_entry_plan
)


from scanners_v7.risk_engine import (
    calculate_risk_plan
)



# ============================================================
# SAFE NUMBER
# ============================================================

def _float(value):

    try:
        return float(value)

    except:

        return 0.0



# ============================================================
# SCORE COMBINER
# ============================================================


def calculate_total_score(
        reversal,
        liquidity,
        derivatives
):


    long_score = 0

    short_score = 0



    # -------------------------
    # REVERSAL
    # -------------------------

    long_score += reversal.get(
        "long_score",
        0
    )


    short_score += reversal.get(
        "short_score",
        0
    )



    # -------------------------
    # LIQUIDITY
    # -------------------------

    long_score += liquidity.get(
        "long_score",
        0
    )


    short_score += liquidity.get(
        "short_score",
        0
    )



    # -------------------------
    # DERIVATIVES
    # -------------------------

    long_score += derivatives.get(
        "long_score",
        0
    )


    short_score += derivatives.get(
        "short_score",
        0
    )



    return {

        "LONG":
        long_score,


        "SHORT":
        short_score

    }



# ============================================================
# SIDE SELECTOR
# ============================================================


def select_side(scores):


    long_score = scores.get(
        "LONG",
        0
    )


    short_score = scores.get(
        "SHORT",
        0
    )


    if long_score > short_score:

        return "LONG"



    elif short_score > long_score:

        return "SHORT"



    return None



# ============================================================
# CONFIDENCE
# ============================================================


def calculate_confidence(
        score
):


    score = _float(score)



    if score >= 80:

        return "VERY HIGH"


    if score >= 65:

        return "HIGH"


    if score >= 45:

        return "MEDIUM"


    if score >= 25:

        return "LOW"



    return "NO SIGNAL"
# ============================================================
# FINAL SIGNAL BUILDER
# ============================================================


def calculate_final_signal(
        symbol,
        momentum,
        reversal,
        liquidity,
        derivatives,
        klines
):


    # =========================
    # SCORE
    # =========================

    scores = calculate_total_score(
        reversal,
        liquidity,
        derivatives
    )


    side = select_side(
        scores
    )



    if not side:


        return {


            "symbol":
            symbol,


            "side":
            "NONE",


            "score":
            0,


            "confidence":
            "NO SIGNAL",


            "reasons":
            []

        }



    final_score = scores.get(
        side,
        0
    )



    confidence = calculate_confidence(
        final_score
    )



    # =========================
    # REASONS
    # =========================

    reasons = []



    if side == "LONG":


        reasons.extend(
            reversal.get(
                "long_reasons",
                []
            )
        )


        reasons.extend(
            liquidity.get(
                "long_reasons",
                []
            )
        )


        reasons.extend(
            derivatives.get(
                "long_reasons",
                []
            )
        )



    else:


        reasons.extend(
            reversal.get(
                "short_reasons",
                []
            )
        )


        reasons.extend(
            liquidity.get(
                "short_reasons",
                []
            )
        )


        reasons.extend(
            derivatives.get(
                "short_reasons",
                []
            )
        )



    # =========================
    # ENTRY ENGINE
    # =========================


    entry_plan = calculate_entry_plan(
        symbol,
        side,
        klines
    )



    # =========================
    # RISK ENGINE
    # =========================


    risk_plan = calculate_risk_plan(
        symbol,
        side,
        entry_plan
    )



    # =========================
    # FINAL OUTPUT
    # =========================


    return {


        "symbol":
        symbol,


        "side":
        side,


        "score":
        final_score,


        "max_score":
        115,


        "confidence":
        confidence,


        "reasons":
        reasons,


        "entry_plan":
        entry_plan,


        "trade_plan":
        risk_plan


    }



# ============================================================
# COMPATIBILITY
# ============================================================


def calculate_entry_plan_signal(
        symbol,
        side,
        klines
):


    entry = calculate_entry_plan(
        symbol,
        side,
        klines
    )


    risk = calculate_risk_plan(
        symbol,
        side,
        entry
    )


    return risk
# ============================================================
# SIGNAL VALIDATOR
# ============================================================


def validate_signal(
        signal
):


    if not signal:

        return False



    if signal.get(
        "side"
    ) not in [
        "LONG",
        "SHORT"
    ]:

        return False



    if signal.get(
        "score",
        0
    ) < 45:

        return False



    trade_plan = signal.get(
        "trade_plan",
        {}
    )



    if not trade_plan:

        return False



    if trade_plan.get(
        "risk_status"
    ) != "READY":

        return False



    if trade_plan.get(
        "risk_reward",
        0
    ) < 1.5:

        return False



    return True



# ============================================================
# CLEAN REASONS
# ============================================================


def clean_reasons(
        reasons
):


    result = []


    for r in reasons:


        if r not in result:

            result.append(r)



    return result



# ============================================================
# FINAL OUTPUT FILTER
# ============================================================


def finalize_signal(
        signal
):


    if not signal:

        return None



    signal["reasons"] = clean_reasons(
        signal.get(
            "reasons",
            []
        )
    )



    if not validate_signal(
        signal
    ):


        signal["confidence"] = "NO SIGNAL"


        return signal



    signal["status"] = "TRADE READY"



    return signal