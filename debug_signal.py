# ============================================================
# MEMEHUNTER AI DEBUG SIGNAL ENGINE
# MARKET DATA DEBUG
# ============================================================


from scanner import scan_market


from api.market import get_klines


from api.funding import get_funding_rate


from api.open_interest import (
    get_open_interest,
    get_oi_change
)


from indicators import analyze_indicators


from strategy import analyze_symbol





def analyze_debug(candidate):


    symbol = candidate["symbol"]


    print()
    print("=" * 60)
    print(symbol)
    print("=" * 60)



    try:


        df = get_klines(

            symbol,

            interval="5m",

            limit=100

        )


        if df is None:

            print("NO KLINE DATA")

            return



        indicators = analyze_indicators(df)



        funding = get_funding_rate(symbol)


        oi = get_open_interest(symbol)


        oi_change = get_oi_change(symbol)



        market_data = {


            "funding": funding,


            "open_interest": oi,


            "oi_change": oi_change,


            "market_type": candidate["type"],


            "change": candidate["change"],


        }



        print()

        print("MARKET DATA")

        print("-" * 40)


        print(

            "Funding:",

            funding

        )


        print(

            "Open Interest:",

            oi

        )


        print(

            "OI Change:",

            oi_change

        )


        print(

            "Market Type:",

            candidate["type"]

        )


        print(

            "24H Change:",

            candidate["change"]

        )



        print()

        print("INDICATORS")

        print("-" * 40)


        print(indicators)



        result = analyze_symbol(

            symbol,

            indicators,

            market_data,

            df

        )



        if result:


            print()

            print("SIGNAL")

            print("-" * 40)


            print(

                "LONG:",

                result["long_probability"]

            )


            print(

                "SHORT:",

                result["short_probability"]

            )


            print()

            print(

                "LONG REASONS:",

                result["long_reasons"]

            )


            print()

            print(

                "SHORT REASONS:",

                result["short_reasons"]

            )



    except Exception as e:


        print(

            "DEBUG ERROR:",

            symbol,

            e

        )






def run_debug():


    print()

    print("DEBUG START")

    print()



    candidates = scan_market()



    print()

    print(

        "CANDIDATES:",

        len(candidates)

    )



    print()



    # فقط 10 تای اول برای تست سریع

    for item in candidates[:10]:


        analyze_debug(item)



    print()

    print("DEBUG FINISHED")





if __name__ == "__main__":


    run_debug()