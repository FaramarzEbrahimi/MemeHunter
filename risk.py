# ============================================================
# MEMEHUNTER AI V2
# RISK ENGINE V11
# SIGNAL QUALITY CALIBRATION
# ============================================================



def final_signal(data):


    long_score = data.get(
        "long_probability",
        0
    )


    short_score = data.get(
        "short_probability",
        0
    )



    if long_score > short_score:


        score = long_score

        side = "LONG"


        reasons = data.get(
            "long_reasons",
            []
        )



    elif short_score > long_score:


        score = short_score

        side = "SHORT"


        reasons = data.get(
            "short_reasons",
            []
        )



    else:


        return {

            "signal": "NO TRADE"

        }




    # ========================================================
    # Probability Calibration
    # ========================================================


    if score > 95:

        score = 95



    # ========================================================
    # Quality Ranking
    # ========================================================


    if score >= 90:


        quality = "SNIPER SETUP"



    elif score >= 80:


        quality = "STRONG SETUP"



    elif score >= 65:


        quality = "TRADE READY"



    elif score >= 50:


        quality = "WATCHLIST"



    else:


        quality = "EARLY SETUP"





    return {


        "signal": side,


        "score": score,


        "quality": quality,


        "reason": reasons

    }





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