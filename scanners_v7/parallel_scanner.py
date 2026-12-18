# ============================================================
# MEMEHUNTER V7
# PARALLEL SCANNER ENGINE
#
# Multi Thread Hunter Score Scanner
# ============================================================


from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)


from config import (
    MAX_WORKERS
)


from scanners_v7.hunter_score import (
    calculate_hunter_score
)





def scan_symbol(symbol):


    try:


        result = calculate_hunter_score(
            symbol
        )


        return result



    except Exception as e:


        print(

            "PARALLEL SCAN ERROR:",

            symbol,

            e

        )


        return {

            "symbol": symbol,

            "signal": "ERROR",

            "probability": 0,

            "level": "ERROR"

        }







def run_parallel_scan(symbols):


    results = []



    print("\n")
    print("=" * 60)
    print("🔥 MEMEHUNTER PARALLEL SCANNER")
    print("=" * 60)


    print(
        "Symbols:",
        len(symbols)
    )


    print(
        "Workers:",
        MAX_WORKERS
    )



    with ThreadPoolExecutor(

        max_workers=MAX_WORKERS

    ) as executor:



        futures = []


        for symbol in symbols:


            futures.append(

                executor.submit(

                    scan_symbol,

                    symbol

                )

            )



        for future in as_completed(futures):


            result = future.result()


            results.append(
                result
            )


            print(

                result.get(
                    "symbol",
                    ""
                ),

                "|",

                result.get(
                    "signal",
                    ""
                ),

                "|",

                result.get(
                    "probability",
                    0
                ),

                "%"

            )



    return results






def filter_strong_signals(

    results,

    minimum_score=75

):


    signals = []



    for item in results:


        if item.get(

            "probability",

            0

        ) >= minimum_score:



            signals.append(
                item
            )



    return signals