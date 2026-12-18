# ============================================================
# MEMEHUNTER V7.5
# AUTO SCANNER SCHEDULER
# ============================================================


import time
import traceback
from datetime import datetime



# Scan interval
SCAN_INTERVAL = 30 * 60



# ============================================================
# TIME
# ============================================================


def get_time():

    return datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )




# ============================================================
# AUTO RUNNER
# ============================================================


def run_scheduler(scan_function):


    scan_number = 1



    print("\n")
    print("=" * 60)
    print("MEMEHUNTER V7.5 AUTO SCANNER")
    print("=" * 60)



    while True:


        try:


            print("\n")
            print("=" * 60)

            print(
                f"SCAN #{scan_number}"
            )


            print(
                "START:",
                get_time()
            )


            print("=" * 60)



            # RUN MAIN SCAN

            scan_function()



            print("\n")
            print(
                "SCAN FINISHED:",
                get_time()
            )



        except Exception as e:


            print(
                "\nSCHEDULER ERROR:",
                e
            )


            traceback.print_exc()



        print("\n")


        print(
            "NEXT SCAN IN 30 MINUTES"
        )


        print(
            "-" * 60
        )



        scan_number += 1



        # countdown

        for remaining in range(
            SCAN_INTERVAL,
            0,
            -1
        ):


            minutes = remaining // 60

            seconds = remaining % 60


            print(

                f"\rNext scan: {minutes:02d}:{seconds:02d}",

                end=""

            )


            time.sleep(1)



        print("\n")