# ============================================================
# MEMEHUNTER V8.9 FINAL
# TOP MOVERS AUTO SCANNER
#
# AI REVIEWER INTEGRATION
# OLLAMA + QWEN
#
# AI فقط لایه تایید است
# بدون تغییر Decision Engine
# بدون تغییر Hunter Score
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
print("AI REVIEWER ENABLED")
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
# AI REVIEWER
# ============================================================


AI_ENABLED = True


try:

    from scanners_v75.ai.ai_manager import AIManager

    from scanners_v75.ai_signal_adapter import (
        build_ai_signal_context
    )


    ai_manager = AIManager()


    print(
        "AI MODULE LOADED"
    )


except Exception as e:


    AI_ENABLED = False

    ai_manager = None


    print(
        "AI MODULE DISABLED:",
        e
    )





# ============================================================
# TELEGRAM
# ============================================================


from telegram_bot import send_telegram





# ============================================================
# BACKTEST IMPORT FIX
# ============================================================


BACKTEST_AVAILABLE = False

run_backtest = None

build_report = None



try:


    from core.backtest_engine import run_backtest

    from core.backtest_report import build_report

    from core.backtest_auditor import run_audit


    BACKTEST_AVAILABLE = True


    print(
        "BACKTEST MODULE LOADED"
    )



except Exception as e:


    print(
        "BACKTEST IMPORT ERROR:",
        repr(e)
    )


    traceback.print_exc()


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
# AUTO BACKTEST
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
                "BACKTEST NOT AVAILABLE"
            )


            return



        result = run_backtest()



        print(
            "BACKTEST COMPLETE"
        )



        if build_report:


            build_report()


            print(
                "REPORT COMPLETE"
            )



        run_audit()


        print(
            "AUDIT COMPLETE"
        )



        last_backtest_time = now




    except Exception as e:


        print(
            "AUTO ANALYTICS ERROR:",
            e
        )


        traceback.print_exc()# ============================================================
# SIGNAL VALIDATION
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




    try:

        confidence = float(
            trade.get(
                "confidence",
                trade.get(
                    "direction_confidence",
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



    if not isinstance(
        reasons,
        list
    ):

        reasons = [
            str(reasons)
        ]




    ai_text = ""



    ai = signal.get(
        "ai_review",
        {}
    )



    if isinstance(
        ai,
        dict
    ) and ai.get(
        "success",
        False
    ):



        ai_text = f"""

<b>🤖 AI REVIEW</b>


Approved:
{ai.get('approved')}


AI Confidence:
{ai.get('confidence')}%


Risk:
{ai.get('risk')}


Summary:
{ai.get('summary')}

"""







    return f"""

🚀 <b>MemeHunter V8.9 FINAL Signal</b>


<b>Symbol:</b>
{signal.get('symbol','')}


<b>Direction:</b>
{signal.get('direction','')}


<b>Level:</b>
{signal.get('level','')}


<b>Score:</b>
{signal.get('score',0)}


<b>Confidence:</b>
{signal.get('confidence',0)}


{ai_text}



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

        print(
    "DEBUG TRADE:",
    symbol,
    trade
)

        if not trade:

            return None




        if not valid_signal(trade):


            print(

                symbol,

                "FILTERED"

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

            confidence = 0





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



            "hunter_score":

                hunter_data,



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



            "decision":

                result.get(
                    "decision",
                    {}
                )

        }




        # ====================================================
        # AI REVIEW
        #
        # AFTER DECISION ENGINE ONLY
        # NO SCORE CHANGE
        # SMART MONEY INCLUDED
        # ====================================================


        if AI_ENABLED and ai_manager:


            try:


                smart_money_data = result.get(
                    "smart_money",
                    {}
                )


                if not smart_money_data:


                    smart_money_data = (
                        signal.get(
                            "decision",
                            {}
                        )
                        .get(
                            "smart_money",
                            {}
                        )
                    )



                ai_context = build_ai_signal_context(


                    symbol,


                    signal.get(
                        "hunter_score",
                        {}
                    ),


                    signal.get(
                        "decision",
                        {}
                    ),


                    smart_money_data


                )



                ai_result = ai_manager.review_signal(


                    ai_context


                )



                if hasattr(
                    ai_result,
                    "to_dict"
                ):


                    ai_result = ai_result.to_dict()



                signal["ai_review"] = ai_result



            except Exception as e:



                signal["ai_review"] = {


                    "success":
                        False,


                    "approved":
                        False,


                    "confidence":
                        0,


                    "risk":
                        "UNKNOWN",


                    "summary":
                        "AI ERROR",


                    "error":
                        str(e)

                }



                traceback.print_exc()



        else:


            signal["ai_review"] = {


                "success":
                    False,


                "approved":
                    False,


                "confidence":
                    0,


                "risk":
                    "DISABLED",


                "summary":
                    "AI DISABLED"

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

            "| AI:",

            signal["ai_review"].get(
                "approved",
                False
            ),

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



        return None# ============================================================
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

        "AI REVIEW LAYER ACTIVE"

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