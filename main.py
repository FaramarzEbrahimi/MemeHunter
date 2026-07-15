# ============================================================
# MEMEHUNTER AI V2
# MAIN ENGINE WITH FUNDING + OI
# ============================================================

from concurrent.futures import ThreadPoolExecutor, as_completed

from config import MAX_WORKERS, TIMEFRAMES

from scanner import scan_market

from api.market import get_klines

from api.funding import get_funding_rate

from api.open_interest import get_open_interest

from indicators import analyze_indicators

from strategy import analyze_symbol



def analyze_coin(symbol):

    try:


        # -------------------------
        # KLINE DATA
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
        # FUNDING + OI
        # -------------------------

        funding = get_funding_rate(

            symbol

        )


        oi = get_open_interest(

            symbol

        )



        market_data = {


            "funding": funding,


            "open_interest": oi,


            "oi_change": 1

        }



        # -------------------------
        # STRATEGY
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





def run():


    print("\n🔥 MEMEHUNTER AI V2")

    print("=" * 60)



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



        jobs = [

            executor.submit(

                analyze_coin,

                symbol

            )

            for symbol in symbols

        ]



        for job in as_completed(jobs):


            data = job.result()


            if data:

                results.append(data)





    long_signals = sorted(

        results,

        key=lambda x:

        x["long_probability"],

        reverse=True

    )



    short_signals = sorted(

        results,

        key=lambda x:

        x["short_probability"],

        reverse=True

    )





    print("\n🟢 TOP LONG SIGNALS")

    print("-" * 50)



    for x in long_signals[:5]:


        print(

            x["symbol"],

            "LONG:",

            x["long_probability"],

            "%",

            x["long_reasons"]

        )





    print("\n🔴 TOP SHORT SIGNALS")

    print("-" * 50)



    for x in short_signals[:5]:


        print(

            x["symbol"],

            "SHORT:",

            x["short_probability"],

            "%",

            x["short_reasons"]

        )





if __name__ == "__main__":

    run()