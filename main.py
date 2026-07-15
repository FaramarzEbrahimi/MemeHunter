# ============================================================
# MEMEHUNTER AI V2
# MAIN ENGINE
# ============================================================

from concurrent.futures import ThreadPoolExecutor, as_completed

from config import (
    MAX_WORKERS,
    TIMEFRAMES
)

from scanner import scan_market

from api.market import get_klines

from indicators import analyze_indicators

from strategy import analyze_symbol



# ------------------------------------------------------------
# Analyze One Coin
# ------------------------------------------------------------

def analyze_coin(symbol):

    try:

        df = get_klines(
            symbol,
            interval=TIMEFRAMES["fast"],
            limit=100
        )


        if df is None:

            return None



        indicators = analyze_indicators(
            df
        )


        result = analyze_symbol(
            symbol,
            indicators
        )


        return result



    except Exception as e:


        print(
            "ERROR:",
            symbol,
            e
        )


        return None



# ------------------------------------------------------------
# Main Scanner
# ------------------------------------------------------------

def run():


    print("\n🔥 MEMEHUNTER AI V2")

    print("=" * 60)


    coins = scan_market()


    symbols = [
        coin["symbol"]
        for coin in coins
    ]


    print(
        "Analyzing:",
        len(symbols),
        "symbols"
    )



    results = []



    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:


        tasks = [

            executor.submit(
                analyze_coin,
                symbol
            )

            for symbol in symbols

        ]



        for future in as_completed(tasks):


            result = future.result()


            if result:

                results.append(
                    result
                )



    # --------------------------------------------------------
    # LONG SIGNALS
    # --------------------------------------------------------

    long_signals = sorted(

        results,

        key=lambda x:
        x["long_probability"],

        reverse=True

    )


    # --------------------------------------------------------
    # SHORT SIGNALS
    # --------------------------------------------------------

    short_signals = sorted(

        results,

        key=lambda x:
        x["short_probability"],

        reverse=True

    )



    print("\n🟢 TOP LONG SIGNALS")

    print("-" * 50)



    for item in long_signals[:5]:


        if item["long_probability"] > 0:


            print(

                item["symbol"],

                "LONG:",

                item["long_probability"],

                "%",

                item["long_reasons"]

            )



    print("\n🔴 TOP SHORT SIGNALS")

    print("-" * 50)



    for item in short_signals[:5]:


        if item["short_probability"] > 0:


            print(

                item["symbol"],

                "SHORT:",

                item["short_probability"],

                "%",

                item["short_reasons"]

            )





if __name__ == "__main__":

    run()