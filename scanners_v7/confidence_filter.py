# ============================================================
# MEMEHUNTER V7
# CONFIDENCE FILTER
#
# Converts score into signal quality
#
# ============================================================


def evaluate_confidence(
        score,
        side,
        reasons
):


    status = "IGNORE"


    # ===============================
    # STRONG SIGNAL
    # ===============================

    if score >= 40:

        status = "STRONG"



    # ===============================
    # WATCH LIST
    # ===============================

    elif score >= 25:

        status = "WATCH"



    # ===============================
    # IGNORE
    # ===============================

    else:

        status = "IGNORE"



    return {


        "side": side,


        "score": score,


        "status": status,


        "reasons": reasons

    }