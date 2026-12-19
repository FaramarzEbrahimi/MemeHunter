# ============================================================
# MEMEHUNTER V7.5
# BINANCE FUTURES TOP MOVERS ENGINE
#
# TOP 50 GAINERS + TOP 50 LOSERS
# ============================================================


import requests_compat as requests
from config import BINANCE_FUTURES_URL



# ============================================================
# GET FUTURES TICKERS
# ============================================================


def get_futures_tickers():

    try:

        url = (
            BINANCE_FUTURES_URL
            +
            "/fapi/v1/ticker/24hr"
        )


        response = requests.get(
            url,
            timeout=15
        )


        return response.json()


    except Exception as e:

        print(
            "TOP MOVERS ERROR:",
            e
        )

        return []




# ============================================================
# FILTER USDT PERPETUAL
# ============================================================


def filter_symbols(data):


    result = []


    for item in data:


        symbol = item.get(
            "symbol",
            ""
        )


        if (
            symbol.endswith("USDT")
            and
            "_" not in symbol
        ):


            result.append(item)



    return result





# ============================================================
# TOP GAINERS
# ============================================================


def get_top_gainers(limit=50):


    data = get_futures_tickers()


    symbols = filter_symbols(
        data
    )


    symbols.sort(

        key=lambda x:

        float(
            x.get(
                "priceChangePercent",
                0
            )
        ),

        reverse=True

    )


    result = []


    for item in symbols[:limit]:


        result.append({

            "symbol":
                item["symbol"],


            "type":
                "GAINER",


            "change":

                float(
                    item.get(
                        "priceChangePercent",
                        0
                    )
                )

        })


    return result





# ============================================================
# TOP LOSERS
# ============================================================


def get_top_losers(limit=50):


    data = get_futures_tickers()


    symbols = filter_symbols(
        data
    )


    symbols.sort(

        key=lambda x:

        float(
            x.get(
                "priceChangePercent",
                0
            )
        )

    )


    result = []


    for item in symbols[:limit]:


        result.append({

            "symbol":
                item["symbol"],


            "type":
                "LOSER",


            "change":

                float(
                    item.get(
                        "priceChangePercent",
                        0
                    )
                )

        })


    return result





# ============================================================
# FINAL CANDIDATES
# ============================================================


def get_candidates():


    print()

    print(
        "🔥 BINANCE FUTURES TOP MOVERS"
    )

    print(
        "="*55
    )



    gainers = get_top_gainers(
        50
    )


    losers = get_top_losers(
        50
    )



    print(
        "GAINERS:",
        len(gainers)
    )


    print(
        "LOSERS:",
        len(losers)
    )



    merged = {}



    for item in gainers + losers:


        symbol = item["symbol"]


        if symbol not in merged:

            merged[symbol] = item



    candidates = list(
        merged.values()
    )



    print(
        "TOTAL CANDIDATES:",
        len(candidates)
    )



    return candidates