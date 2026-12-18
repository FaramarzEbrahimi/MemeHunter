# ============================================================
# MEMEHUNTER V7.5
# Risk Manager
#
# Dynamic Risk Engine
#
# Features:
# - Entry Zone
# - ATR Stop Loss
# - Dynamic TP1 / TP2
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
# ATR Calculation
# ============================================================


def calculate_atr(
        candles,
        period=14
):


    if not candles or len(candles) < period + 1:

        return 0



    try:


        trs = []



        for i in range(
            1,
            len(candles)
        ):


            high = float(
                candles[i][2]
            )


            low = float(
                candles[i][3]
            )


            prev_close = float(
                candles[i-1][4]
            )



            tr = max(

                high - low,

                abs(
                    high - prev_close
                ),

                abs(
                    low - prev_close
                )

            )


            trs.append(tr)




        atr = sum(
            trs[-period:]
        ) / period



        return atr



    except Exception:


        return 0





# ============================================================
# Entry Zone
# ============================================================


def calculate_entry_zone(
        price,
        atr,
        direction
):


    if atr <= 0:


        return {

            "low": price,

            "high": price

        }




    if direction == "LONG":


        return {


            "low":

                round(
                    price - (atr * 0.3),
                    6
                ),


            "high":

                round(
                    price + (atr * 0.3),
                    6
                )

        }




    elif direction == "SHORT":


        return {


            "low":

                round(
                    price - (atr * 0.3),
                    6
                ),


            "high":

                round(
                    price + (atr * 0.3),
                    6
                )

        }



    return {


        "low": price,

        "high": price

    }





# ============================================================
# Dynamic Risk Levels
# ============================================================


def calculate_risk_levels(

        price,

        atr,

        direction

):


    if atr <= 0:


        atr = price * 0.01




    if direction == "LONG":



        stop_loss = (

            price

            -

            atr * 1.5

        )


        tp1 = (

            price

            +

            atr * 2

        )


        tp2 = (

            price

            +

            atr * 3.5

        )





    elif direction == "SHORT":



        stop_loss = (

            price

            +

            atr * 1.5

        )


        tp1 = (

            price

            -

            atr * 2

        )


        tp2 = (

            price

            -

            atr * 3.5

        )




    else:


        return {


            "stop_loss": "-",

            "tp1": "-",

            "tp2": "-"

        }





    return {


        "stop_loss":

            round(
                stop_loss,
                6
            ),



        "tp1":

            round(
                tp1,
                6
            ),



        "tp2":

            round(
                tp2,
                6
            )

    }





# ============================================================
# MAIN RISK FUNCTION
# ============================================================


def build_trade_levels(

        price,

        candles,

        direction

):


    atr = calculate_atr(

        candles

    )



    entry = calculate_entry_zone(

        price,

        atr,

        direction

    )



    levels = calculate_risk_levels(

        price,

        atr,

        direction

    )



    return {


        "entry_zone":

        {

            "low":

                entry["low"],


            "high":

                entry["high"]

        },



        "atr":

            round(
                atr,
                6
            ),



        "stop_loss":

            levels["stop_loss"],



        "tp1":

            levels["tp1"],



        "tp2":

            levels["tp2"]

    }