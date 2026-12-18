# ============================================================
# MEMEHUNTER AI V6.3
# MAIN ENGINE
# BINANCE FUTURES SNIPER
# TELEGRAM + HISTORY READY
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


# ================================
# HISTORY
# ================================

from history import save_history



# ================================
# TELEGRAM
# ================================

try:

    from telegram_bot import send_telegram


except Exception:


    def send_telegram(message):

        pass




# ============================================================
# ANALYZE SINGLE COIN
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





        result["symbol"] = symbol


        result["market_type"] = candidate["type"]


        result["change"] = candidate["change"]


        result["direction"] = direction





        confirmation = confirm_reversal(

            df,

            result["signal"]

        )



        result["confirmation"] = confirmation




        return result





    except Exception as e:


        print(

            "ANALYZE ERROR:",

            candidate.get("symbol"),

            e

        )


        return None





# ============================================================
# TELEGRAM MESSAGE BUILDER
# ============================================================


def create_message(results):


    message = ""


    message += "🔥 MEMEHUNTER AI V6.3\n"


    message += "====================\n\n"




    for item in results[:10]:


        final = item.get(

            "final",

            {}

        )


        confirmation = item.get(

            "confirmation",

            {}

        )



        message += (

            f"🪙 {item.get('symbol')}\n"

        )


        message += (

            f"📌 SIDE: {final.get('signal')}\n"

        )


        message += (

            f"📊 SCORE: {final.get('score')}%\n"

        )


        message += (

            f"✅ CONFIRM: {confirmation.get('score',0)}%\n"

        )


        message += (

            f"📈 TYPE: {item.get('market_type')}\n"

        )


        message += (

            f"💡 {final.get('reason',[])}\n\n"

        )




    return message
# ============================================================
# RUN ENGINE
# ============================================================


def run():


    print()

    print(
        "🔥 MEMEHUNTER AI V6.2"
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


        futures = [

            executor.submit(
                analyze_coin,
                item
            )

            for item in candidates

        ]


        for future in as_completed(futures):


            data = future.result()


            if data:

                results.append(data)




    final_results = []



    for item in results:


        signal = final_signal(item)



        if signal["signal"] != "NO TRADE":


            item["final"] = signal


            final_results.append(item)




    print()

    print(
        "BEFORE FILTER:",
        len(final_results)
    )



    final_results = filter_signals(
        final_results
    )



    print()

    print(
        "🔥 MEMEHUNTER AI V6.2 SNIPER RADAR"
    )

    print(
        "=" * 60
    )



    if not final_results:


        print(
            "NO HIGH QUALITY SIGNAL"
        )

        return []




    for item in final_results[:10]:


        final = item.get(
            "final",
            {}
        )


        confirmation = item.get(
            "confirmation",
            {}
        )


        print()

        print(
            item["symbol"]
        )


        print(
            "SIDE:",
            final.get("signal")
        )


        print(
            "PROBABILITY:",
            final.get("score"),
            "%"
        )


        print(
            "QUALITY:",
            final.get("quality")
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
            "REASONS:",
            final.get(
                "reason",
                []
            )
        )


        plan = create_trade_plan(
            final.get("signal")
        )


        if plan:


            print(
                "ENTRY:",
                plan.get("entry")
            )


            print(
                "SL:",
                plan.get("stop_loss")
            )


            print(
                "TP1:",
                plan.get("take_profit_1")
            )


            print(
                "TP2:",
                plan.get("take_profit_2")
            )


        print(
            "-" * 50
        )



    # ========================================================
    # SAVE HISTORY
    # ========================================================


    for item in final_results:


        try:

            save_history(item)


        except Exception as e:


            print(
                "HISTORY ERROR:",
                e
            )



    # ========================================================
    # TELEGRAM
    # ========================================================


    try:


        telegram_text = create_message(
            final_results
        )


        send_telegram(
            telegram_text
        )


        print(
            "✅ TELEGRAM SENT"
        )


    except Exception as e:


        print(
            "TELEGRAM ERROR:",
            e
        )



    print()

    print(
        "✅ SCAN FINISHED"
    )


    return final_results



# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    run()
    # ============================================================
# FORMAT TELEGRAM MESSAGE
# ============================================================


def create_message(results):


    message = ""

    message += "🔥 MEMEHUNTER AI V6.2\n"
    message += "====================\n\n"


    for item in results[:10]:


        final = item.get(
            "final",
            {}
        )


        confirmation = item.get(
            "confirmation",
            {}
        )


        message += (
            f"🪙 {item.get('symbol')}\n"
        )


        message += (
            f"📌 SIDE: {final.get('signal')}\n"
        )


        message += (
            f"📊 SCORE: {final.get('score')}%\n"
        )


        message += (
            f"✅ CONFIRM: {confirmation.get('score',0)}%\n"
        )


        message += (
            f"⭐ QUALITY: {final.get('quality')}\n"
        )


        message += (
            f"📈 TYPE: {item.get('market_type')}\n"
        )


        message += (
            f"💡 REASON: {final.get('reason',[])}\n\n"
        )


        message += (
            "--------------------\n"
        )


    return message




# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    run()