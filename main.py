# ============================================================
# MEMEHUNTER AI V2
# MAIN ENGINE
# Funding + Real OI Delta Engine
# ============================================================


from concurrent.futures import ThreadPoolExecutor, as_completed


from config import MAX_WORKERS, TIMEFRAMES


from scanner import scan_market


from api.market import get_klines


from api.funding import get_funding_rate


from api.open_interest import (
    get_open_interest,
    get_oi_change
)


from indicators import analyze_indicators


from strategy import analyze_symbol





# ------------------------------------------------------------
# Analyze Single Coin
# ------------------------------------------------------------


def analyze_coin(symbol):


    try:


        # -------------------------
        # MARKET DATA
        # -------------------------

        df = get_klines(

            symbol,

            interval=TIMEFRAMES["fast"],

            limit=100

        )


        if df is None:

            return None



        # -------------------------
        # INDICATORS
        # -------------------------

        indicators = analyze_indicators(

            df

        )



        # -------------------------
        # FUNDING
        # -------------------------

        funding = get_funding_rate(

            symbol

        )



        # -------------------------
        # OPEN INTEREST
        # -------------------------

        oi = get_open_interest(

            symbol

        )


        oi_change = get_oi_change(

            symbol

        )



        market_data = {


            "funding": funding,


            "open_interest": oi,


            "oi_change": oi_change

        }



        # -------------------------
        # STRATEGY ENGINE
        # -------------------------

        result = analyze_symbol(

            symbol,

            indicators,

            market_data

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
# RUN SCANNER
# ------------------------------------------------------------


def run():



    print()

    print(
        "🔥 MEMEHUNTER AI V2"
    )

    print(
        "=" * 60
    )



    coins = scan_market()



    symbols = [

        x["symbol"]

        for x in coins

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



        for task in as_completed(tasks):


            result = task.result()


            if result:

                results.append(result)





    # -------------------------
    # LONG SORT
    # -------------------------


    long_signals = sorted(

        results,

        key=lambda x:

        x["long_probability"],

        reverse=True

    )



    # -------------------------
    # SHORT SORT
    # -------------------------


    short_signals = sorted(

        results,

        key=lambda x:

        x["short_probability"],

        reverse=True

    )





    print()

    print(
        "🟢 TOP LONG SIGNALS"
    )

    print(
        "-" * 50
    )



    for item in long_signals[:5]:


        print(

            item["symbol"],

            "LONG:",

            item["long_probability"],

            "%",

            item["long_reasons"]

        )





    print()

    print(
        "🔴 TOP SHORT SIGNALS"
    )

    print(
        "-" * 50
    )



    for item in short_signals[:5]:


        print(

            item["symbol"],

            "SHORT:",

            item["short_probability"],

            "%",

            item["short_reasons"]

        )







if __name__ == "__main__":


    run()