# ============================================================
# MEMEHUNTER AI V3
# SMART RISK ENGINE V2
# ATR STYLE TRADE PLAN
# ============================================================


def calculate_risk_reward(signal, probability, price=None, atr=None):


    if price is None:

        price = 1



    if atr is None:

        atr = price * 0.01





    # ========================================================
    # LONG
    # ========================================================


    if signal == "LONG":



        if probability >= 85:


            stop_distance = atr * 2.5

            tp1_distance = atr * 4

            tp2_distance = atr * 7



        elif probability >= 70:


            stop_distance = atr * 2

            tp1_distance = atr * 3

            tp2_distance = atr * 5



        else:


            stop_distance = atr * 1.5

            tp1_distance = atr * 2

            tp2_distance = atr * 3





        return {


            "entry": round(price, 8),


            "stop_loss":
                round(price - stop_distance, 8),


            "tp1":
                round(price + tp1_distance, 8),


            "tp2":
                round(price + tp2_distance, 8),


            "risk_reward":
                "1:3"


        }





    # ========================================================
    # SHORT
    # ========================================================


    elif signal == "SHORT":



        if probability >= 85:


            stop_distance = atr * 2.5

            tp1_distance = atr * 4

            tp2_distance = atr * 7



        elif probability >= 70:


            stop_distance = atr * 2

            tp1_distance = atr * 3

            tp2_distance = atr * 5



        else:


            stop_distance = atr * 1.5

            tp1_distance = atr * 2

            tp2_distance = atr * 3





        return {


            "entry": round(price, 8),


            "stop_loss":
                round(price + stop_distance, 8),


            "tp1":
                round(price - tp1_distance, 8),


            "tp2":
                round(price - tp2_distance, 8),


            "risk_reward":
                "1:3"


        }





    return None







# ============================================================
# FINAL SIGNAL ENGINE
# ============================================================


def final_signal(data):


    long_prob = data.get(
        "long_probability",
        0
    )


    short_prob = data.get(
        "short_probability",
        0
    )



    if long_prob > short_prob:


        signal = "LONG"

        score = long_prob

        reason = data.get(
            "long_reasons",
            []
        )



    else:


        signal = "SHORT"

        score = short_prob

        reason = data.get(
            "short_reasons",
            []
        )




    if score >= 85:


        quality = "🔥 SNIPER SETUP"



    elif score >= 70:


        quality = "⚡ HIGH QUALITY"



    elif score >= 55:


        quality = "WATCHLIST"



    else:


        quality = "EARLY SETUP"





    return {


        "signal": signal,


        "score": score,


        "quality": quality,


        "reason": reason


    }







# ============================================================
# COMPATIBILITY TRADE PLAN
# ============================================================


def create_trade_plan(signal):



    if signal == "LONG":



        return {


            "side": "LONG",


            "entry": "MARKET",


            "stop_loss": "-ATR",


            "take_profit_1": "+ATR x4",


            "take_profit_2": "+ATR x7",


        }




    elif signal == "SHORT":



        return {


            "side": "SHORT",


            "entry": "MARKET",


            "stop_loss": "+ATR",


            "take_profit_1": "-ATR x4",


            "take_profit_2": "-ATR x7",


        }




    return None