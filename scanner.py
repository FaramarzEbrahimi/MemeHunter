# ============================================================
# MEMEHUNTER AI V2
# MARKET SCANNER V2
# BINANCE FUTURES TOP GAINER / LOSER
# ============================================================


from api.futures_scanner import (
    get_top_gainers,
    get_top_losers
)



# ------------------------------------------------------------
# Remove unwanted symbols
# ------------------------------------------------------------


BLACKLIST = [

    "BTCUSDT",
    "ETHUSDT",
    "BNBUSDT",
    "SOLUSDT",
    "USDCUSDT"

]





# ------------------------------------------------------------
# Fast Candidate Filter
# ------------------------------------------------------------


def fast_filter(item):


    symbol = item["symbol"]


    if symbol in BLACKLIST:

        return False



    change = item.get(
        "change",
        0
    )



    # فقط حرکت‌های مهم

    if abs(change) < 5:

        return False



    return True





# ------------------------------------------------------------
# Main Scanner
# ------------------------------------------------------------


def scan_market():


    candidates = []



    print()

    print(
        "🔥 BINANCE FUTURES SCANNER"
    )

    print(
        "=" * 55
    )



    # -----------------------------
    # Top Gainers
    # -----------------------------


    gainers = get_top_gainers(

        50

    )



    print(

        "Top Gainers:",

        len(gainers)

    )




    # -----------------------------
    # Top Losers
    # -----------------------------


    losers = get_top_losers(

        50

    )



    print(

        "Top Losers:",

        len(losers)

    )





    for item in gainers:


        if fast_filter(item):


            candidates.append({

                "symbol": item["symbol"],

                "type": "PUMP",

                "change": item["change"]

            })





    for item in losers:


        if fast_filter(item):


            candidates.append({

                "symbol": item["symbol"],

                "type": "DUMP",

                "change": item["change"]

            })






    # حذف تکراری‌ها


    final = []


    seen = set()



    for item in candidates:


        if item["symbol"] not in seen:


            final.append(item)


            seen.add(
                item["symbol"]
            )





    print()

    print(

        "Final Candidates:",

        len(final)

    )



    for x in final[:20]:


        print(

            x["symbol"],

            x["type"],

            x["change"],

            "%"

        )



    return final