# ============================================================
# MEMEHUNTER AI V6.1
# AUTO SCANNER LOOP
# RUN MAIN.PY ONLY
# SCAN EVERY 30 MINUTES
# ============================================================


import time
from datetime import datetime


from main import run



# 30 Minutes
SCAN_INTERVAL = 1800



def start_loop():


    print()

    print(
        "🔥 MEMEHUNTER AUTO LOOP STARTED"
    )

    print(
        "=" * 60
    )


    print(
        "SCAN INTERVAL:",
        SCAN_INTERVAL // 60,
        "MINUTES"
    )


    print(
        "=" * 60
    )



    while True:


        try:


            print()

            print(
                "🕒 START SCAN:",
                datetime.now()
            )


            print(
                "=" * 60
            )



            # RUN MAIN ENGINE

            run()



            print()

            print(
                "✅ SCAN FINISHED"
            )


            print(
                "⏳ WAITING",
                SCAN_INTERVAL // 60,
                "MINUTES FOR NEXT SCAN..."
            )


            print(
                "=" * 60
            )



        except KeyboardInterrupt:


            print()

            print(
                "🛑 LOOP STOPPED BY USER"
            )

            break



        except Exception as e:


            print()

            print(
                "LOOP ERROR:",
                e
            )



        time.sleep(
            SCAN_INTERVAL
        )






if __name__ == "__main__":


    start_loop()