# ============================================================
# MEMEHUNTER AI V2
# MARKET SCANNER
# ============================================================

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import (
    BINANCE_FUTURES_URL,
    MAX_SYMBOLS,
    MAX_WORKERS,
)

from api.binance import get_usdt_symbols



# ------------------------------------------------------------
# Get 24h Ticker Data
# ------------------------------------------------------------

def get_ticker_data():

    url = f"{BINANCE_FUTURES_URL}/fapi/v1/ticker/24hr"


    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        return response.json()


    except Exception as e:

        print("Ticker Error:", e)

        return []



# ------------------------------------------------------------
# Analyze Single Symbol
# ------------------------------------------------------------

def analyze_symbol(item):

    try:

        symbol = item["symbol"]

        change = float(
            item["priceChangePercent"]
        )

        volume = float(
            item["quoteVolume"]
        )


        return {

            "symbol": symbol,

            "change": change,

            "volume": volume

        }


    except Exception:

        return None



# ------------------------------------------------------------
# Build Market Candidates
# ------------------------------------------------------------

def scan_market():


    print(
        "\n🔥 MEMEHUNTER MARKET SCANNER"
    )

    print(
        "=" * 55
    )


    symbols = get_usdt_symbols()


    tickers = get_ticker_data()


    results = []


    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:


        tasks = []


        for item in tickers:


            if item["symbol"] in symbols:

                tasks.append(
                    executor.submit(
                        analyze_symbol,
                        item
                    )
                )


        for future in as_completed(tasks):

            result = future.result()


            if result:

                results.append(result)



    # Sort by absolute movement

    results.sort(
        key=lambda x: abs(x["change"]),
        reverse=True
    )


    return results[:MAX_SYMBOLS]



# ------------------------------------------------------------
# Display Scanner Result
# ------------------------------------------------------------

def show_candidates():


    coins = scan_market()


    print(
        "\nTOP MARKET MOVERS"
    )

    print(
        "-" * 55
    )


    for coin in coins[:20]:


        print(
            coin["symbol"],
            "|",
            round(coin["change"],2),
            "%",
            "| Volume:",
            round(
                coin["volume"]/1000000,
                2
            ),
            "M"
        )



if __name__ == "__main__":

    show_candidates()