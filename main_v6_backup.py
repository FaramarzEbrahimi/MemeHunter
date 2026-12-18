# ============================================================
# MEMEHUNTER AI V6
# BINANCE FUTURES SNIPER ENGINE
# AI SCORE + CONFIRMATION FUSION
# ============================================================


from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)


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


from direction import detect_direction


from confirmation import confirm_reversal


from ai_score import (
    calculate_ai_score,
    get_ai_status
)



print()

print("🔥 MEMEHUNTER AI V6")

print("=" * 60)
# ============================================================
# ANALYZE COIN
# ============================================================


def analyze_coin(candidate):


    try:


        symbol = candidate["symbol"]



        df = get_klines(

            symbol,

            interval=TIMEFRAMES["fast"],

            limit=100

        )



        if df is None:

            return None



        indicators = analyze_indicators(df)



        funding = get_funding_rate(symbol)



        oi = get_open_interest(symbol)



        oi_change = get_oi_change(symbol)



        whale = analyze_whale_pressure(df)



        exhaustion = detect_pump_exhaustion(df)



        liquidation = detect_liquidation_pressure(df)



        direction = detect_direction(candidate)



        market_data = {


            "funding": funding,


            "open_interest": oi,


            "oi_change": oi_change,


            "df": df,


            "whale": whale,


            "exhaustion": exhaustion,


            "liquidation": liquidation,


            "direction": direction,


            "market_type": candidate["type"],


            "change": candidate["change"]

        }



        result = analyze_symbol(

            symbol,

            indicators,

            market_data,

            df

        )



        if result is None:

            return None



        result["market_type"] = candidate["type"]


        result["change"] = candidate["change"]


        result["direction"] = direction



        # ============================================
        # REVERSAL CONFIRMATION
        # ============================================


        confirmation = confirm_reversal(

            df,

            result["signal"]

        )



        result["confirmation"] = confirmation



        return result




    except Exception as e:


        print(

            "ERROR:",

            candidate.get("symbol"),

            e

        )


        return None
    # ============================================================
# RUN ENGINE
# ============================================================


def run():


    print()

    print(
        "🔥 MEMEHUNTER AI V6"
    )


    print(
        "=" * 60
    )



    candidates = scan_market()



    print()

    print(
        "Analyzing:",
        len(candidates),
        "symbols"
    )



    results = []



    with ThreadPoolExecutor(

        max_workers=MAX_WORKERS

    ) as executor:



        tasks = [


            executor.submit(

                analyze_coin,

                item

            )

            for item in candidates

        ]



        for task in as_completed(tasks):


            data = task.result()


            if data:


                results.append(data)





    final_results = []



    for item in results:



        signal = final_signal(item)



        if signal["signal"] != "NO TRADE":



            item["final"] = signal


            confirmation = item.get(

                "confirmation",

                {}

            )



            ai_score = calculate_ai_score(

                signal["score"],

                confirmation.get(

                    "score",

                    0

                )

            )



            signal["ai_score"] = ai_score


            signal["ai_status"] = get_ai_status(

                ai_score

            )



            final_results.append(item)






    print("BEFORE FILTER:", len(final_results))
    final_results = filter_signals(

        final_results

    )







    print()

    print(

        "🔥 MEMEHUNTER AI V6 SNIPER RADAR"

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



        confirmation = item.get(

            "confirmation",

            {}

        )



        print()


        print(

            item["symbol"]

        )



        print(

            "MARKET TYPE:",

            item.get(

                "market_type",

                ""

            ),

            item.get(

                "change",

                0

            ),

            "%"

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

            "CONFIRMATION:",

            confirmation.get(

                "score",

                0

            ),

            "%"

        )



        print(

            "AI FINAL SCORE:",

            final.get(

                "ai_score",

                0

            ),

            "%"

        )



        print(

            "AI STATUS:",

            final.get(

                "ai_status",

                ""

            )

        )



        print(

            "REASONS:",

            final.get(

                "reason",

                []

            )

        )



        print(

            "CONFIRM REASONS:",

            confirmation.get(

                "reasons",

                []

            )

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

                plan["take_profit_1"]

            )


            print(

                "TP2:",

                plan["take_profit_2"]

            )



        print(

            "-" * 50

        )
if __name__ == "__main__":
    run()
    # ============================================================
# AI SCORING ENGINE
# ============================================================


def calculate_ai_score(
    probability,
    confirmation
):


    score = (

        probability * 0.6

        +

        confirmation * 0.4

    )


    if score > 100:

        score = 100



    return int(score)




def get_ai_status(score):


    if score >= 90:

        return "🔥 ULTRA SNIPER"



    elif score >= 80:

        return "🔥 SNIPER"



    elif score >= 70:

        return "⚡ HIGH QUALITY"



    elif score >= 60:

        return "WATCHLIST"



    else:

        return "LOW QUALITY"





# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    run()