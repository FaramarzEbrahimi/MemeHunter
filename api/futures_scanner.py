# ============================================================
# MemeHunter V7.5
# Binance Futures Scanner
# ============================================================

"""
Provides:

Top 50 Gainers
Top 50 Losers

No strategy.
No scoring.
"""


from api.binance_client import safe_request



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
# All Futures Tickers
# ============================================================


def get_all_futures_symbols():


    data = safe_request(

        "/fapi/v1/ticker/24hr"

    )


    if not data:

        return []


    return data





# ============================================================
# Top Gainers
# ============================================================


def get_top_gainers(limit=50):


    data = get_all_futures_symbols()



    results = []



    for item in data:


        symbol = item.get(

            "symbol"

        )



        if not symbol.endswith(

            "USDT"

        ):

            continue



        if symbol in BLACKLIST:

            continue



        try:

            change = float(

                item.get(

                    "priceChangePercent",

                    0

                )

            )


        except Exception:

            continue



        results.append({

            "symbol": symbol,

            "change": change

        })



    results.sort(

        key=lambda x:

        x["change"],

        reverse=True

    )


    return results[:limit]





# ============================================================
# Top Losers
# ============================================================


def get_top_losers(limit=50):


    data = get_all_futures_symbols()



    results = []



    for item in data:


        symbol = item.get(

            "symbol"

        )



        if not symbol.endswith(

            "USDT"

        ):

            continue



        if symbol in BLACKLIST:

            continue



        try:

            change = float(

                item.get(

                    "priceChangePercent",

                    0

                )

            )


        except Exception:

            continue



        results.append({

            "symbol": symbol,

            "change": change

        })



    results.sort(

        key=lambda x:

        x["change"]

    )


    return results[:limit]