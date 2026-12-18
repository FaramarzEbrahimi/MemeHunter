# ============================================================
# MEMEHUNTER V8.7
# LIVE AI SCANNER
#
# TOP MOVERS + V75 PIPELINE
#
# Architecture:
#
# TOP MOVERS
#      |
# V75 PIPELINE
#      |
# Market Structure
#      |
# Derivatives
#      |
# Hunter Score
#      |
# Decision Engine
#      |
# Signal Level
#      |
# Trade Formatter
#
# ============================================================


import time


from api.top_movers import get_candidates
from api.market import get_market_changes


from v75_pipeline import run_v75_pipeline



SCAN_INTERVAL = 1800


MIN_SCORE = 75





# ============================================================
# SAFE VALUE
# ============================================================


def safe_float(
        value,
        default=0
):

    try:

        return float(value)

    except:

        return default





# ============================================================
# ANALYZE SYMBOL
# ============================================================


def analyze_symbol(
        item
):


    symbol = item.get(
        "symbol"
    )


    mover_type = item.get(
        "type",
        ""
    )


    change = item.get(
        "change",
        0
    )


    print("\n")
    print("="*65)
    print(symbol)
    print(
        mover_type,
        change
    )
    print("="*65)



    try:



        # ====================================================
        # MARKET DATA
        # ====================================================


        market = get_market_changes(
            symbol
        )



        if not market:


            print(
                "NO MARKET DATA"
            )

            return None





        # ====================================================
        # REQUIRED PIPELINE INPUT
        # ====================================================


        result = run_v75_pipeline(

            symbol,


            safe_float(
                market.get(
                    "price",
                    0
                )
            ),


            safe_float(
                market.get(
                    "volume",
                    0
                )
            ),


            safe_float(
                market.get(
                    "change_24h",
                    change
                )
            ),


            safe_float(
                market.get(
                    "change_15m",
                    0
                )
            ),


            safe_float(
                market.get(
                    "change_5m",
                    0
                )
            ),


            safe_float(
                market.get(
                    "change_1m",
                    0
                )
            ),


            safe_float(
                market.get(
                    "oi_change",
                    0
                )
            ),


            safe_float(
                market.get(
                    "oi_momentum",
                    0
                )
            ),


            safe_float(
                market.get(
                    "volume_ratio",
                    1
                )
            ),


            safe_float(
                market.get(
                    "acceleration",
                    0
                )
            ),


            safe_float(
                market.get(
                    "funding",
                    0
                )
            )

        )




        hunter = result.get(
            "hunter",
            {}
        )


        decision = result.get(
            "decision",
            {}
        )



        score = hunter.get(
            "total_score",
            0
        )



        print("\nHUNTER")
        print(
            hunter
        )


        print("\nDECISION")
        print(
            decision
        )




        if score >= MIN_SCORE:


            print("\n")
            print(
                "🔥🔥🔥 LIVE SIGNAL 🔥🔥🔥"
            )


            print(
                result
            )


            return result




        else:


            print(
                "LOW SCORE"
            )


        return None





    except Exception as e:


        print(
            "ANALYZE ERROR",
            symbol,
            e
        )


        return None






# ============================================================
# MAIN LOOP
# ============================================================


def run():


    print("\n")
    print("="*65)
    print(
        "🔥 MEMEHUNTER V8.7 LIVE SCANNER"
    )
    print("="*65)



    while True:



        try:



            candidates = get_candidates()



            print()

            print(
                "SCAN SIZE:",
                len(candidates)
            )



            signals = []



            for item in candidates:



                result = analyze_symbol(
                    item
                )


                if result:


                    signals.append(
                        result
                    )





            print("\n")
            print("="*65)
            print(
                "🔥 TOP SIGNALS"
            )
            print("="*65)



            if signals:



                signals.sort(

                    key=lambda x:

                    x.get(
                        "hunter",
                        {}
                    ).get(
                        "total_score",
                        0
                    ),

                    reverse=True

                )



                for s in signals:


                    print()

                    print(
                        s
                    )



            else:


                print(
                    "NO HIGH CONFIDENCE SIGNAL"
                )




            print()

            print(
                "NEXT SCAN IN 30 MINUTES"
            )



            time.sleep(
                SCAN_INTERVAL
            )




        except KeyboardInterrupt:


            print(
                "STOPPED"
            )

            break




        except Exception as e:


            print(
                "MAIN ERROR",
                e
            )


            time.sleep(
                30
            )






# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    run()