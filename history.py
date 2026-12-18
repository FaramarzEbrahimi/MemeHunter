# ============================================================
# MEMEHUNTER HISTORY LOGGER
# ============================================================

import csv
import os
from datetime import datetime



HISTORY_FILE = "history.csv"



def save_history(item):


    try:


        final = item.get(
            "final",
            {}
        )


        confirmation = item.get(
            "confirmation",
            {}
        )



        row = {


            "time":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),


            "symbol":
            item.get(
                "symbol",
                ""
            ),


            "market_type":
            item.get(
                "market_type",
                ""
            ),


            "change":
            item.get(
                "change",
                0
            ),


            "side":
            final.get(
                "signal",
                ""
            ),


            "probability":
            final.get(
                "score",
                0
            ),


            "confirmation":
            confirmation.get(
                "score",
                0
            ),


            "ai_score":
            final.get(
                "ai_score",
                0
            ),


            "status":
            final.get(
                "ai_status",
                ""
            )

        }



        file_exists = os.path.isfile(
            HISTORY_FILE
        )



        with open(

            HISTORY_FILE,

            "a",

            newline="",

            encoding="utf-8"

        ) as f:



            writer = csv.DictWriter(

                f,

                fieldnames=row.keys()

            )



            if not file_exists:

                writer.writeheader()



            writer.writerow(row)



        print(
            "💾 HISTORY SAVED:",
            row["symbol"]
        )



    except Exception as e:


        print(
            "HISTORY ERROR:",
            e
        )