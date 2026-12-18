# ============================================================
# MemeHunter V7.5
# Persistent Open Interest History Engine
#
# Features:
# - Current OI
# - Previous OI
# - OI Change %
# - OI Momentum
# - Persistent Storage
# ============================================================


import os
import json
import time


from api.derivatives import get_open_interest





# ============================================================
# Storage File
# ============================================================


HISTORY_FILE = "oi_history.json"





# ============================================================
# Load History
# ============================================================


def load_history():


    try:


        if not os.path.exists(HISTORY_FILE):

            return {}



        with open(

            HISTORY_FILE,

            "r"

        ) as f:


            return json.load(f)



    except Exception as e:


        print(

            "OI HISTORY LOAD ERROR:",

            e

        )


        return {}





# ============================================================
# Save History
# ============================================================


def save_history(data):


    try:


        with open(

            HISTORY_FILE,

            "w"

        ) as f:


            json.dump(

                data,

                f,

                indent=4

            )


    except Exception as e:


        print(

            "OI HISTORY SAVE ERROR:",

            e

        )





# ============================================================
# Calculate Change
# ============================================================


def calculate_change(

        current,

        previous

):


    if previous == 0:

        return 0



    return (

        (

            current - previous

        )

        /

        previous

    ) * 100





# ============================================================
# Update OI Snapshot
# ============================================================


def update_oi(symbol):


    current_oi = get_open_interest(

        symbol

    )



    if current_oi == 0:


        return {


            "symbol":

                symbol,


            "current":

                0,


            "change":

                0,


            "momentum":

                0

        }





    history_data = load_history()



    if symbol not in history_data:


        history_data[symbol] = []





    records = history_data[symbol]



    now = time.time()



    records.append(


        {


            "time":

                now,


            "oi":

                current_oi

        }


    )





    # Keep last 50 snapshots

    if len(records) > 50:


        records = records[-50:]



    history_data[symbol] = records



    save_history(

        history_data

    )





    # First scan

    if len(records) < 2:


        return {


            "symbol":

                symbol,


            "current":

                round(

                    current_oi,

                    2

                ),


            "change":

                0,


            "momentum":

                0

        }





    previous = records[-2]["oi"]



    change = calculate_change(

        current_oi,

        previous

    )





    # Momentum against 5 records ago

    if len(records) >= 5:


        old = records[-5]["oi"]


        momentum = calculate_change(

            current_oi,

            old

        )


    else:


        momentum = change





    return {


        "symbol":

            symbol,


        "current":

            round(

                current_oi,

                2

            ),



        "change":

            round(

                change,

                3

            ),



        "momentum":

            round(

                momentum,

                3

            )

    }





# ============================================================
# Public Function
# ============================================================


def get_oi_snapshot(symbol):


    return update_oi(

        symbol

    )