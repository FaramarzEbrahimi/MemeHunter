# ============================================================
# MEMEHUNTER AI V2
# FINAL RISK & SIGNAL ENGINE
# ============================================================


# ------------------------------------------------------------
# Confidence Level
# ------------------------------------------------------------

def get_confidence(score):


    if score >= 80:

        return "STRONG"


    elif score >= 60:

        return "GOOD"


    elif score >= 40:

        return "WEAK"


    else:

        return "LOW"





# ------------------------------------------------------------
# Final Signal Resolver
# ------------------------------------------------------------

def final_signal(data):


    long_score = data.get(
        "long_probability",
        0
    )


    short_score = data.get(
        "short_probability",
        0
    )



    # اختلاف برای جلوگیری از سیگنال متناقض

    difference = abs(
        long_score - short_score
    )



    if difference < 10:

        return {

            "signal": "NO TRADE",

            "score": max(
                long_score,
                short_score
            ),

            "confidence": "CONFLICT",

            "reason": "LONG/SHORT conflict"

        }



    # LONG

    if long_score > short_score:


        return {


            "signal": "LONG",


            "score": long_score,


            "confidence":
                get_confidence(
                    long_score
                ),


            "reason":
                data.get(
                    "long_reasons",
                    []
                )

        }




    # SHORT

    else:


        return {


            "signal": "SHORT",


            "score": short_score,


            "confidence":
                get_confidence(
                    short_score
                ),


            "reason":
                data.get(
                    "short_reasons",
                    []
                )

        }






# ------------------------------------------------------------
# Trade Plan
# ------------------------------------------------------------

def create_trade_plan(signal):


    if signal == "LONG":


        return {


            "entry": "CURRENT PRICE",


            "stop_loss": "-2%",


            "tp1": "+3%",


            "tp2": "+5%"


        }



    elif signal == "SHORT":


        return {


            "entry": "CURRENT PRICE",


            "stop_loss": "+2%",


            "tp1": "-3%",


            "tp2": "-5%"


        }



    return None