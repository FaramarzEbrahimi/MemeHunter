# ============================================================
# MEMEHUNTER V7.2
# RISK ENGINE
#
# Futures Trade Management
#
# TP1  = 4 ATR
# TP2  = 7 ATR
# Trailing after TP1
# Partial Exit
# ============================================================


def calculate_risk_plan(
        symbol,
        side,
        entry_data
):


    try:


        if not entry_data.get(
            "confirmed",
            False
        ):


            return {

                "symbol": symbol,
                "side": side,
                "risk_status": "ENTRY NOT CONFIRMED"

            }




        zone = entry_data.get(
            "entry_zone",
            {}
        )



        low = zone.get(
            "low",
            0
        )


        high = zone.get(
            "high",
            0
        )


        atr = entry_data.get(
            "atr",
            0
        )



        if low == 0 or high == 0 or atr == 0:


            return {

                "symbol": symbol,
                "side": side,
                "risk_status": "NO DATA"

            }



        # Fix reversed zone

        if low > high:

            low, high = high, low




        # Entry

        entry = (
            low + high
        ) / 2




        # ====================================================
        # SHORT
        # ====================================================


        if side == "SHORT":


            stop_loss = entry + (
                atr * 2
            )


            tp1 = entry - (
                atr * 4
            )


            tp2 = entry - (
                atr * 7
            )


            if tp2 <= 0:

                tp2 = entry * 0.7




            trailing = {

                "enabled": True,

                "activate_after":

                    "TP1",

                "distance":

                    round(
                        atr * 2,
                        8
                    )

            }




        # ====================================================
        # LONG
        # ====================================================


        else:


            stop_loss = entry - (
                atr * 2
            )


            tp1 = entry + (
                atr * 4
            )


            tp2 = entry + (
                atr * 7
            )



            trailing = {

                "enabled": True,

                "activate_after":

                    "TP1",

                "distance":

                    round(
                        atr * 2,
                        8
                    )

            }




        # ====================================================
        # RR
        # ====================================================


        risk = abs(
            entry - stop_loss
        )


        reward = abs(
            tp2 - entry
        )



        if risk:


            rr = round(
                reward / risk,
                2
            )


        else:


            rr = 0




        return {


            "symbol":

                symbol,


            "side":

                side,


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
                ),


            "partial_exit":

            {


                "tp1_close_percent":

                    50,


                "tp2_close_percent":

                    50

            },


            "trailing_stop":

                trailing,


            "risk_reward":

                rr,


            "risk_status":

                "READY"

        }




    except Exception as e:


        return {

            "symbol":
                symbol,

            "side":
                side,

            "error":
                str(e),

            "risk_status":
                "FAILED"

        }