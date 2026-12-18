# ============================================================
# MEMEHUNTER V7
# RISK MANAGER
#
# Entry / Stop Loss / Take Profit Calculator
# ============================================================


def calculate_trade_levels(
    symbol,
    signal,
    price
):

    """
    Calculate trading levels.

    LONG:
        SL = -2%
        TP1 = +4%
        TP2 = +8%

    SHORT:
        SL = +2%
        TP1 = -4%
        TP2 = -8%
    """



    if price <= 0:

        return {

            "symbol": symbol,

            "error": "Invalid price"

        }



    if signal == "LONG":


        entry = price


        stop_loss = price * 0.98


        tp1 = price * 1.04


        tp2 = price * 1.08



    elif signal == "SHORT":


        entry = price


        stop_loss = price * 1.02


        tp1 = price * 0.96


        tp2 = price * 0.92



    else:


        return {


            "symbol": symbol,

            "signal": "NO TRADE",

            "entry": None,

            "stop_loss": None,

            "tp1": None,

            "tp2": None

        }




    return {


        "symbol":
            symbol,


        "signal":
            signal,


        "entry":
            round(
                entry,
                8
            ),


        "stop_loss":
            round(
                stop_loss,
                8
            ),


        "tp1":
            round(
                tp1,
                8
            ),


        "tp2":
            round(
                tp2,
                8
            )

    }