# ============================================================
# MEMEHUNTER V7.5
# HUNTER SCORE ENGINE
#
# FINAL SCORING SYSTEM
#
# Market Structure      70
#
# 24H Trend             20
# 15M Context           10
# 5M Reversal           20
# 1M Trigger            20
#
# Confirmation          30
#
# Open Interest         15
# Volume Spike          10
# Funding                5
#
# TOTAL                 100
#
# ============================================================


from scanners_v7.reversal_engine import calculate_reversal_score
from scanners_v7.derivatives_engine import calculate_derivatives_score
from api.momentum import get_momentum
from scanners_v7.risk_manager import calculate_trade_levels



MIN_SIGNAL_SCORE = 75



# ============================================================
# SIGNAL LEVEL
# ============================================================

def get_signal_level(score):


    if score >= 90:

        return "ELITE SIGNAL"


    elif score >= 75:

        return "STRONG SIGNAL"


    elif score >= 60:

        return "SETUP"


    elif score >= 40:

        return "WATCH"


    else:

        return "IGNORE"




# ============================================================
# MAIN SCORE ENGINE
# ============================================================


def calculate_hunter_score(symbol):


    long_score = 0
    short_score = 0


    reasons = []



    # ========================================================
    # MARKET STRUCTURE
    # MAX 70
    # ========================================================


    structure = calculate_reversal_score(

        symbol

    )



    long_score += structure.get(

        "long_score",

        0

    )


    short_score += structure.get(

        "short_score",

        0

    )



    if structure.get("long_reasons"):


        reasons.extend(

            structure["long_reasons"]

        )



    if structure.get("short_reasons"):


        reasons.extend(

            structure["short_reasons"]

        )





    # ========================================================
    # DERIVATIVES CONFIRMATION
    # MAX 30
    #
    # OI 15
    # Volume 10
    # Funding 5
    # ========================================================


    derivatives = calculate_derivatives_score(

        symbol

    )



    long_score += derivatives.get(

        "long_score",

        0

    )


    short_score += derivatives.get(

        "short_score",

        0

    )



    if derivatives.get("long_reasons"):


        reasons.extend(

            derivatives["long_reasons"]

        )



    if derivatives.get("short_reasons"):


        reasons.extend(

            derivatives["short_reasons"]

        )





    # ========================================================
    # FINAL SIDE
    # ========================================================


    if long_score > short_score:


        signal = "LONG"

        probability = long_score



    elif short_score > long_score:


        signal = "SHORT"

        probability = short_score



    else:


        signal = "NEUTRAL"

        probability = 0





    # ========================================================
    # TRADE LEVELS
    # ========================================================


    entry = 0

    stop_loss = 0

    tp1 = 0

    tp2 = 0



    try:


        momentum = get_momentum(

            symbol

        )


        entry = momentum.get(

            "price",

            0

        )



        if signal != "NEUTRAL":


            levels = calculate_trade_levels(

                symbol,

                signal,

                entry

            )


            stop_loss = levels["stop_loss"]

            tp1 = levels["tp1"]

            tp2 = levels["tp2"]



    except Exception:


        momentum = {}





    # ========================================================
    # RESULT
    # ========================================================


    return {


        "symbol":

            symbol,


        "signal":

            signal,



        "probability":

            min(

                int(probability),

                100

            ),



        "level":

            get_signal_level(

                probability

            ),



        "entry":

            entry,



        "stop_loss":

            stop_loss,



        "tp1":

            tp1,



        "tp2":

            tp2,



        "reasons":

            list(

                set(

                    reasons

                )

            ),



        "market_structure":

            structure,



        "derivatives":

            derivatives


    }