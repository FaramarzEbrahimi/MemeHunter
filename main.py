# ============================================================
# MEMEHUNTER AI V2
# MAIN ENGINE V6
# + CONTEXT ENGINE
# + LIQUIDATION ENGINE
# ============================================================


from concurrent.futures import ThreadPoolExecutor, as_completed


from config import (
    MAX_WORKERS,
    TIMEFRAMES
)


from scanner import scan_market


from api.market import get_klines


from api.funding import get_funding_rate


from api.open_interest import (
    get_open_interest,
    get_oi_change
)


from indicators import analyze_indicators


from strategy import analyze_symbol


from risk import (
    final_signal,
    create_trade_plan
)


from filter import filter_signals


from whale import analyze_whale_pressure


from exhaustion import detect_pump_exhaustion


from liquidation import detect_liquidation_pressure





# ============================================================
# ANALYZE COIN
# ============================================================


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




        funding = get_funding_rate(

            symbol

        )



        oi = get_open_interest(

            symbol

        )



        oi_change = get_oi_change(

            symbol

        )





        # ====================================================
        # EXTRA ENGINES
        # ====================================================


        whale = analyze_whale_pressure(

            df

        )



        exhaustion = detect_pump_exhaustion(

            df

        )



        liquidation = detect_liquidation_pressure(

            df

        )






        market_data = {


            "funding": funding,


            "open_interest": oi,


            "oi_change": oi_change,


            "df": df,


            "whale": whale,


            "exhaustion": exhaustion,


            "liquidation": liquidation

        }






        # ====================================================
        # IMPORTANT:
        # SEND DF TO CONTEXT ENGINE
        # ====================================================


        result = analyze_symbol(

            symbol,

            indicators,

            market_data,

            df

        )



        return result





    except Exception as e:


        print(

            "ERROR:",

            symbol,

            e

        )


        return None







# ============================================================
# RUN ENGINE
# ============================================================


def run():



    print()

    print(
        "🔥 MEMEHUNTER AI V2"
    )

    print(
        "=" * 60
    )




    symbols_data = scan_market()




    symbols = [

        x["symbol"]

        for x in symbols_data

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


            data = task.result()



            if data:


                results.append(data)









    final_results = []




    for item in results:



        signal = final_signal(

            item

        )



        if signal["signal"] != "NO TRADE":



            item["final"] = signal


            final_results.append(item)






    final_results = filter_signals(

        final_results

    )






    print()

    print(

        "🔥 MEMEHUNTER TRADE RADAR"

    )


    print(

        "=" * 60

    )






    if not final_results:


        print(

            "NO HIGH QUALITY SIGNAL"

        )

        return






    for item in final_results[:10]:


        final = item["final"]



        print()


        print(

            item["symbol"]

        )



        print(

            "SIDE:",

            final["signal"]

        )



        print(

            "PROBABILITY:",

            final["score"],

            "%"

        )



        print(

            "STATUS:",

            final["quality"]

        )



        print(

            "REASONS:",

            final["reason"]

        )




        plan = create_trade_plan(

            final["signal"]

        )



        if plan:


            print(

                "ENTRY:",

                plan["entry"]

            )


            print(

                "SL:",

                plan["stop_loss"]

            )


            print(

                "TP1:",

                plan["tp1"]

            )


            print(

                "TP2:",

                plan["tp2"]

            )



        print(

            "-" * 40

        )






if __name__ == "__main__":

    run()