# ============================================================
# MEMEHUNTER V8.9
# AUTO BACKTEST SCHEDULER V3
#
# BACKTEST + REPORT
# EVERY 12 HOURS
#
# PATH SAFE VERSION
# EXE COMPATIBLE
# ============================================================


import os
import time
import subprocess
import sys

from datetime import datetime



# ============================================================
# PROJECT ROOT
# ============================================================


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)



# ============================================================
# SETTINGS
# ============================================================


INTERVAL = 12 * 60 * 60

TIMEOUT = 300



# ============================================================
# FILE PATHS
# ============================================================


BACKTEST_ENGINE = os.path.join(

    PROJECT_ROOT,

    "core",

    "backtest_engine.py"

)



REPORT_ENGINE = os.path.join(

    PROJECT_ROOT,

    "core",

    "backtest_report.py"

)





# ============================================================
# RUN PYTHON FILE
# ============================================================


def run_python_file(file_path, name):


    print()

    print("=" * 60)

    print(name)

    print("=" * 60)



    try:


        result = subprocess.run(

            [
                sys.executable,
                file_path
            ],


            cwd=PROJECT_ROOT,


            capture_output=True,


            text=True,


            timeout=TIMEOUT


        )




        if result.stdout:


            print(
                result.stdout
            )




        if result.stderr:


            print(
                "ERROR OUTPUT:"
            )


            print(
                result.stderr
            )




        if result.returncode != 0:


            print(

                name,

                "FAILED"

            )


            return False




        print(

            name,

            "SUCCESS"

        )


        return True




    except subprocess.TimeoutExpired:


        print(

            name,

            "TIMEOUT"

        )


        return False




    except Exception as e:


        print(

            name,

            "ERROR:",

            e

        )


        return False






# ============================================================
# FULL ANALYTICS CYCLE
# ============================================================


def run_cycle():


    print()

    print("=" * 60)

    print(

        "AUTO BACKTEST + REPORT",

        datetime.now()

    )

    print("=" * 60)





    # =========================
    # STEP 1
    # =========================


    backtest_ok = run_python_file(

        BACKTEST_ENGINE,

        "STEP 1: BACKTEST ENGINE"

    )





    if not backtest_ok:


        print(

            "BACKTEST FAILED - REPORT SKIPPED"

        )


        return False





    # =========================
    # STEP 2
    # =========================


    report_ok = run_python_file(

        REPORT_ENGINE,

        "STEP 2: REPORT ENGINE"

    )





    if not report_ok:


        print(

            "REPORT FAILED"

        )


        return False





    print()

    print(

        "AUTO ANALYTICS COMPLETE"

    )


    return True






# ============================================================
# LOOP
# ============================================================


def main():


    print(

        "MEMEHUNTER V8.9 AUTO ANALYTICS V3"

    )


    print(

        "BACKTEST + REPORT EVERY 12 HOURS"

    )





    while True:


        try:


            run_cycle()




        except Exception as e:


            print(

                "AUTO BACKTEST ERROR:",

                e

            )





        print()


        print(

            "NEXT BACKTEST IN 12 HOURS"

        )





        time.sleep(

            INTERVAL

        )






# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    main()