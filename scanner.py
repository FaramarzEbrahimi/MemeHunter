# ============================================================
# MemeHunter V7.5
# Market Scanner
# Binance Futures
# ============================================================


from api.futures_scanner import (
    get_top_gainers,
    get_top_losers
)



# ============================================================
# Filter
# ============================================================


BLACKLIST = [

    "BTCUSDT",
    "ETHUSDT",
    "BNBUSDT",
    "SOLUSDT",
    "USDCUSDT"

]



# ============================================================
# Candidate Filter
# ============================================================


def fast_filter(item):


    symbol = item.get(

        "symbol",

        ""

    )


    if symbol in BLACKLIST:

        return False



    change = item.get(

        "change",

        0

    )



    if abs(change) < 5:

        return False



    return True





# ============================================================
# Market Scanner
# ============================================================


def scan_market():



    print()

    print(

        "🔥 MEMEHUNTER V7.5 MARKET SCANNER"

    )

    print(

        "=" * 60

    )



    candidates = []



    gainers = get_top_gainers(

        50

    )


    losers = get_top_losers(

        50

    )



    raw_count = len(gainers) + len(losers)



    print(

        "Raw Candidates:",

        raw_count

    )





    for item in gainers:


        item["type"] = "PUMP"


        if fast_filter(item):


            candidates.append(item)




    for item in losers:


        item["type"] = "DUMP"


        if fast_filter(item):


            candidates.append(item)






    # remove duplicates

    final = []

    seen = set()



    for item in candidates:


        symbol = item["symbol"]


        if symbol not in seen:


            final.append(item)

            seen.add(symbol)






    print()

    print(

        "Final Candidates:",

        len(final)

    )



    for item in final[:20]:


        print(

            item["symbol"],

            "|",

            item["type"],

            "|",

            item["change"],

            "%"

        )



    return final