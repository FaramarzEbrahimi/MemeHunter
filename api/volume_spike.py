# ============================================================
# MemeHunter V7.5
# Volume Spike Engine
# ============================================================

"""
Real Volume Analysis Layer

Provides:

- Current Volume
- Average Volume
- Volume Ratio
- Volume Acceleration

No scoring.
Only data preparation.
"""


import pandas as pd



from api.market import get_klines





# ============================================================
# Volume Ratio
# ============================================================


def calculate_volume_ratio(df):


    if df is None:

        return 0



    if len(df) < 20:

        return 0




    current_volume = df.iloc[-1]["volume"]



    average_volume = (

        df["volume"]

        .iloc[-20:-1]

        .mean()

    )



    if average_volume == 0:

        return 0




    ratio = (

        current_volume

        /

        average_volume

    )



    return round(

        ratio,

        3

    )





# ============================================================
# Volume Acceleration
# ============================================================


def calculate_volume_acceleration(df):


    if df is None:

        return 0



    if len(df) < 10:

        return 0




    recent = (

        df["volume"]

        .iloc[-5:]

        .mean()

    )



    previous = (

        df["volume"]

        .iloc[-10:-5]

        .mean()

    )



    if previous == 0:

        return 0




    acceleration = (

        (recent - previous)

        /

        previous

    ) * 100



    return round(

        acceleration,

        3

    )





# ============================================================
# Main Function
# ============================================================


def get_volume_data(symbol):


    try:


        df = get_klines(

            symbol,

            interval="5m",

            limit=50

        )



        if df is None:


            return {


                "symbol": symbol,


                "volume_ratio": 0,


                "acceleration": 0


            }




        return {


            "symbol":

                symbol,


            "volume_ratio":

                calculate_volume_ratio(
                    df
                ),



            "acceleration":

                calculate_volume_acceleration(
                    df
                )

        }




    except Exception as e:


        print(

            "VOLUME ERROR:",

            symbol,

            e

        )



        return {


            "symbol": symbol,


            "volume_ratio": 0,


            "acceleration": 0

        }