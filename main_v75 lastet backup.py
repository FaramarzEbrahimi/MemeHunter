# ============================================================
# MEMEHUNTER V8.9
# TOP MOVERS AUTO SCANNER
#
# Binance Futures
# TOP 50 GAINERS + TOP 50 LOSERS
#
# Reversal Hunter + EARLY SIGNAL MODE
#
# ============================================================


import time
import traceback


from datetime import datetime


from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)



print("\n" + "=" * 60)
print("MEMEHUNTER V8.9")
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



# ============================================================
# ENGINE
# ============================================================


from scanners_v75.v8_engine import process_v8_symbol



# ============================================================
# TELEGRAM
# ============================================================


from telegram_bot import send_telegram



# ============================================================
# EXCEL
# ============================================================


from api.excel_logger import save_signal




# ============================================================
# SETTINGS
# ============================================================


SCAN_INTERVAL = 30 * 60



# Early Signal Minimum Score

EARLY_MIN_SCORE = 70



# ============================================================
# SIGNAL VALIDATION V8.9
#
# Normal + Early Signal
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





    # ========================================================
    # EARLY SIGNAL CHECK
    # ========================================================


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







    # ========================================================
    # NORMAL SIGNAL CHECK
    # ========================================================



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

                0

            )

            or 0

        )


    except:


        hunter_score = 0






    signal_level = trade.get(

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





    if (

        signal_level == "ELITE"

        and

        confidence >= 75

    ):

        return True





    return False




# ============================================================
# END PART 1/3
# ============================================================# ============================================================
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

🚀 <b>MemeHunter V8.9 Signal</b>


{early_text}


<b>Symbol:</b>
{signal.get('symbol','')}


<b>Direction:</b>
{signal.get('direction','')}


<b>Quality:</b>
{signal.get('signal_quality','')}


<b>Signal Level:</b>
{signal.get('level','')}


<b>Hunter Score:</b>
{signal.get('score',0)}


<b>Confidence:</b>
{signal.get('confidence',0)}


<b>Entry Zone:</b>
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

                trade.get(

                    "signal_quality",

                    "D"

                ),

                "H:",

                trade.get(

                    "hunter_score",

                    0

                ),

                "C:",

                trade.get(

                    "direction_confidence",

                    0

                )

            )


            return None







        # ====================================================
        # HUNTER DATA SAFE EXTRACTION
        # ====================================================


        hunter_data = result.get(

            "hunter_score",

            {}

        )



        if not isinstance(

            hunter_data,

            dict

        ):


            hunter_data = {}






        decision = result.get(

            "decision",

            {}

        )



        if not isinstance(

            decision,

            dict

        ):


            decision = {}







        # ====================================================
        # SCORE EXTRACTION
        # ====================================================


        score = trade.get(

            "hunter_score",

            None

        )



        if score is None:


            score = hunter_data.get(

                "total_score",

                0

            )




        try:


            score = float(score)


        except:


            score = 0






        early_signal = trade.get(

            "early_signal",

            {}

        )



        if not isinstance(

            early_signal,

            dict

        ):


            early_signal = {}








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

                    decision.get(

                        "direction",

                        "UNKNOWN"

                    )

                ),




            "signal_quality":

                trade.get(

                    "signal_quality",

                    "D"

                ),




            "level":

                trade.get(

                    "signal_level",

                    decision.get(

                        "signal_level",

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

                    float(

                        trade.get(

                            "direction_confidence",

                            decision.get(

                                "confidence",

                                0

                            )

                        )

                        or 0

                    ),

                    2

                ),

# ====================================================
# SCORE BREAKDOWN FOR EXCEL
# ====================================================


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

                early_signal

        }







        elapsed = round(

            time.time()

            -

            start,

            2

        )






        print(

            symbol,

            "|",

            signal["direction"],

            "|",

            signal["signal_quality"],

            "| H:",

            signal["score"],

            "| C:",

            signal["confidence"],

            "| EARLY:",

            early_signal.get(

                "signal",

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



        return None




# ============================================================
# END PART 2/3
# ============================================================# ============================================================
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






        # ====================================================
        # BEST SIGNALS FIRST
        # ====================================================


        signals.sort(

            key=lambda x:


            (

                1

                if x.get(

                    "early_signal",

                    {}

                ).get(

                    "signal",

                    False

                )

                else 0,


                float(

                    x.get(

                        "score",

                        0

                    )

                    or 0

                )

            ),


            reverse=True

        )








        for signal in signals:



            print("\n")

            print(signal)





            # =========================
            # EXCEL
            # =========================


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







            # =========================
            # TELEGRAM
            # =========================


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






    while True:



        try:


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





        time.sleep(

            SCAN_INTERVAL

        )






# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    main()



# ============================================================
# END OF MEMEHUNTER V8.9
# ============================================================