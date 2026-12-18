# ============================================================
# MEMEHUNTER V8.9 FINAL
# TOP MOVERS AUTO SCANNER
#
# EXE SAFE VERSION
# AUTO BACKTEST FIXED
# ============================================================


import os
import sys
import time
import traceback


from datetime import datetime


from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)



print("\n" + "=" * 60)
print("MEMEHUNTER V8.9 FINAL")
print("TOP MOVERS AUTO SCANNER")
print("=" * 60)



# ============================================================
# CONFIG
# ============================================================


from config import MAX_WORKERS



# ============================================================
# API
# ============================================================


from api.top_movers import get_candidates

from api.excel_logger import save_signal



# ============================================================
# ENGINE
# ============================================================


from scanners_v75.v8_engine import process_v8_symbol



# ============================================================
# TELEGRAM
# ============================================================


from telegram_bot import send_telegram



# ============================================================
# BACKTEST IMPORT FIX
# ============================================================

try:

    from core.backtest_engine import run_backtest

    from core.backtest_report import build_report

    BACKTEST_AVAILABLE = True


except Exception as e:

    print(
        "BACKTEST IMPORT ERROR:",
        e
    )

    BACKTEST_AVAILABLE = False




# ============================================================
# SETTINGS
# ============================================================


SCAN_INTERVAL = 30 * 60


BACKTEST_INTERVAL = 12 * 60 * 60


EARLY_MIN_SCORE = 70



last_backtest_time = 0





# ============================================================
# PROJECT ROOT
# ============================================================


def get_project_root():


    if getattr(
        sys,
        "frozen",
        False
    ):


        exe_dir = os.path.dirname(
            sys.executable
        )


        if os.path.exists(
            os.path.join(
                exe_dir,
                "core"
            )
        ):

            return exe_dir



        parent_dir = os.path.dirname(
            exe_dir
        )


        if os.path.exists(
            os.path.join(
                parent_dir,
                "core"
            )
        ):

            return parent_dir



        return exe_dir



    return os.path.dirname(
        os.path.abspath(__file__)
    )





# ============================================================
# AUTO BACKTEST + REPORT FIXED
# ============================================================


def run_auto_analytics():


    global last_backtest_time



    now = time.time()



    if now - last_backtest_time < BACKTEST_INTERVAL:

        return




    print("\n")

    print("=" * 60)

    print(
        "AUTO BACKTEST + REPORT"
    )

    print("=" * 60)





    try:


        if not BACKTEST_AVAILABLE:


            print(
                "BACKTEST MODULE NOT AVAILABLE"
            )


            return





        print(
            "STEP 1: BACKTEST ENGINE"
        )



        result = run_backtest()



        print(
            "BACKTEST COMPLETE"
        )





        print(
            "STEP 2: REPORT ENGINE"
        )



        report = build_report()



        print(
            "REPORT COMPLETE"
        )



        last_backtest_time = now





    except Exception as e:


        print(
            "AUTO ANALYTICS ERROR:",
            e
        )


        traceback.print_exc()# ============================================================
# SIGNAL VALIDATION V8.9
# ============================================================


def valid_signal(trade):


    if not trade:

        return False




    direction = trade.get(

        "direction",

        "WATCH"

    )




    if direction not in (

        "LONG",

        "SHORT"

    ):

        return False






    early_signal = trade.get(

        "early_signal",

        {}

    )





    if isinstance(

        early_signal,

        dict

    ):



        if early_signal.get(

            "signal",

            False

        ):



            early_score = float(

                early_signal.get(

                    "early_score",

                    0

                )

                or 0

            )




            if early_score >= EARLY_MIN_SCORE:

                return True






    try:


        confidence = float(

            trade.get(

                "direction_confidence",

                trade.get(

                    "confidence",

                    0

                )

            )

            or 0

        )


    except:


        confidence = 0






    try:


        hunter_score = float(

            trade.get(

                "hunter_score",

                trade.get(

                    "score",

                    0

                )

            )

            or 0

        )


    except:


        hunter_score = 0





    level = trade.get(

        "signal_level",

        trade.get(

            "level",

            ""

        )

    )






    if hunter_score >= 75 and confidence >= 70:

        return True




    if hunter_score >= 65 and confidence >= 80:

        return True





    if level == "ELITE" and confidence >= 75:

        return True





    return False







# ============================================================
# TELEGRAM FORMAT
# ============================================================


def build_telegram_message(signal):


    reasons = signal.get(

        "reasons",

        []

    )




    early = signal.get(

        "early_signal",

        {}

    )



    early_text = ""




    if isinstance(

        early,

        dict

    ):



        if early.get(

            "signal",

            False

        ):



            early_text = f"""

<b>⚡ EARLY SIGNAL</b>

Type:
{early.get('signal_type','EARLY')}

Early Score:
{early.get('early_score',0)}

"""





    return f"""

🚀 <b>MemeHunter V8.9 FINAL Signal</b>


{early_text}


<b>Symbol:</b>
{signal.get('symbol','')}


<b>Direction:</b>
{signal.get('direction','')}


<b>Quality:</b>
{signal.get('signal_quality','')}


<b>Level:</b>
{signal.get('level','')}


<b>Score:</b>
{signal.get('score',0)}


<b>Confidence:</b>
{signal.get('confidence',0)}


<b>Entry:</b>
{signal.get('entry_zone','N/A')}


<b>Stop Loss:</b>
{signal.get('stop_loss','N/A')}


<b>TP1:</b>
{signal.get('tp1','N/A')}


<b>TP2:</b>
{signal.get('tp2','N/A')}


<b>Reasons:</b>

{', '.join(reasons)}


<i>{signal.get('time','')}</i>

"""






# ============================================================
# ANALYZE SYMBOL
# ============================================================


def analyze_symbol(symbol):


    start = time.time()



    try:


        print(
            "\nAnalyzing",
            symbol
        )




        result = process_v8_symbol(

            symbol

        )




        if not result:

            return None





        trade = result.get(

            "trade",

            {}

        )




        if not trade:

            return None






        if not valid_signal(trade):


            print(

                symbol,

                "FILTERED",

                "H:",

                trade.get(

                    "hunter_score",

                    0

                ),

                "C:",

                trade.get(

                    "confidence",

                    0

                )

            )


            return None





        hunter_data = result.get(

            "hunter_score",

            {}

        )





        if not isinstance(

            hunter_data,

            dict

        ):

            hunter_data = {}





        score = trade.get(

            "hunter_score",

            hunter_data.get(

                "total_score",

                0

            )

        )




        try:

            score = float(score)

        except:

            score = 0





        confidence = trade.get(

            "direction_confidence",

            trade.get(

                "confidence",

                0

            )

        )




        try:

            confidence = float(confidence)


        except:

            confidence = 0# ============================================================
# CONTINUE ANALYZE SYMBOL
# ============================================================


        signal = {


            "time":

                datetime.now().strftime(

                    "%Y-%m-%d %H:%M:%S"

                ),



            "symbol":

                symbol,



            "direction":

                trade.get(

                    "direction",

                    "UNKNOWN"

                ),



            "signal_quality":

                trade.get(

                    "signal_quality",

                    "D"

                ),



            "level":

                trade.get(

                    "signal_level",

                    trade.get(

                        "level",

                        ""

                    )

                ),



            "score":

                round(

                    score,

                    2

                ),



            "confidence":

                round(

                    confidence,

                    2

                ),



            "market_score":

                hunter_data.get(

                    "market_structure",

                    {}

                ).get(

                    "score",

                    0

                ),



            "derivatives_score":

                hunter_data.get(

                    "derivatives",

                    {}

                ).get(

                    "score",

                    0

                ),



            "exhaustion_score":

                hunter_data.get(

                    "exhaustion",

                    {}

                ).get(

                    "score",

                    0

                ),



            "entry_zone":

                trade.get(

                    "entry_zone",

                    "N/A"

                ),



            "stop_loss":

                trade.get(

                    "stop_loss",

                    "N/A"

                ),



            "tp1":

                trade.get(

                    "tp1",

                    "N/A"

                ),



            "tp2":

                trade.get(

                    "tp2",

                    "N/A"

                ),



            "reasons":

                trade.get(

                    "reasons",

                    []

                ),



            "early_signal":

                trade.get(

                    "early_signal",

                    {}

                )

        }





        elapsed = round(

            time.time() - start,

            2

        )




        print(

            symbol,

            "|",

            signal["direction"],

            "|",

            signal["level"],

            "| SCORE:",

            signal["score"],

            "| C:",

            signal["confidence"],

            "|",

            elapsed,

            "s"

        )




        return signal






    except Exception as e:


        print(

            "ERROR",

            symbol,

            e

        )


        traceback.print_exc()



        return None







# ============================================================
# RUN SCAN
# ============================================================


def run_scan():



    print("\n")

    print("=" * 60)


    print(

        "NEW SCAN",

        datetime.now()

    )


    print("=" * 60)





    try:



        candidates = get_candidates()




        if not candidates:


            print(

                "NO CANDIDATES"

            )


            return





        symbols = [



            item.get(

                "symbol"

            )

            if isinstance(

                item,

                dict

            )

            else item



            for item in candidates



        ]





        print(

            "TOTAL CANDIDATES:",

            len(symbols)

        )





        signals = []





        with ThreadPoolExecutor(

            max_workers=MAX_WORKERS

        ) as executor:



            futures = {



                executor.submit(

                    analyze_symbol,

                    symbol

                ):

                symbol



                for symbol in symbols



            }





            for future in as_completed(futures):


                symbol = futures[future]



                try:


                    result = future.result()



                    if result:


                        signals.append(

                            result

                        )



                except Exception as e:



                    print(

                        "THREAD ERROR",

                        symbol,

                        e

                    )








        print("\n")

        print("=" * 60)

        print(

            "FINAL SIGNALS"

        )

        print("=" * 60)





        if not signals:


            print(

                "NO VALID SIGNALS"

            )


            return






        signals.sort(


            key=lambda x:


            float(

                x.get(

                    "score",

                    0

                )

                or 0

            ),


            reverse=True



        )







        for signal in signals:



            print("\n")

            print(signal)






            try:



                save_signal(

                    signal

                )



                print(

                    "EXCEL SAVED"

                )



            except Exception as e:



                print(

                    "EXCEL ERROR:",

                    e

                )






            try:



                message = build_telegram_message(

                    signal

                )



                send_telegram(

                    message

                )



                print(

                    "TELEGRAM SENT"

                )



            except Exception as e:



                print(

                    "TELEGRAM ERROR:",

                    e

                )






    except Exception as e:



        print(

            "SCAN ERROR:",

            e

        )


        traceback.print_exc()








# ============================================================
# MAIN LOOP
# ============================================================


def main():



    print(

        "TOP MOVERS MODE ACTIVE"

    )



    print(

        "AUTO LOOP EVERY 30 MINUTES"

    )



    print(

        "AUTO BACKTEST EVERY 12 HOURS"

    )







    while True:



        try:



            run_auto_analytics()


            run_scan()





        except KeyboardInterrupt:



            print()

            print(

                "SCANNER STOPPED BY USER"

            )


            break





        except Exception as e:



            print(

                "MAIN LOOP ERROR",

                e

            )


            traceback.print_exc()






        print()


        print(

            "WAITING FOR NEXT SCAN"

        )


        print(

            "NEXT SCAN IN 30 MINUTES"

        )






        try:



            time.sleep(

                SCAN_INTERVAL

            )



        except KeyboardInterrupt:



            print()

            print(

                "EXIT REQUEST RECEIVED"

            )


            break







# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    try:


        main()



    except KeyboardInterrupt:



        print()

        print(

            "MEMEHUNTER CLOSED"

        )




    except Exception as e:



        print(

            "FATAL ERROR:",

            e

        )


        traceback.print_exc()



# ============================================================
# END MEMEHUNTER V8.9 FINAL
# ============================================================