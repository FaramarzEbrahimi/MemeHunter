# ============================================================
# MEMEHUNTER AI V2
# BINANCE FUTURES GAINER LOSER SCANNER V1
# ============================================================


import requests



BASE_URL = "https://fapi.binance.com"



def get_all_futures_symbols():


    try:


        url = BASE_URL + "/fapi/v1/ticker/24hr"


        response = requests.get(

            url,

            timeout=10

        )


        data = response.json()



        return data



    except Exception as e:


        print(
            "FUTURES SYMBOL ERROR:",
            e
        )


        return []






def get_top_gainers(limit=50):


    data = get_all_futures_symbols()



    results = []



    for item in data:


        symbol = item.get(
            "symbol"
        )


        change = float(
            item.get(
                "priceChangePercent",
                0
            )
        )



        if symbol.endswith(
            "USDT"
        ):


            results.append({

                "symbol": symbol,

                "change": change

            })



    results.sort(

        key=lambda x: x["change"],

        reverse=True

    )


    return results[:limit]







def get_top_losers(limit=50):


    data = get_all_futures_symbols()



    results = []



    for item in data:


        symbol = item.get(
            "symbol"
        )


        change = float(
            item.get(
                "priceChangePercent",
                0
            )
        )



        if symbol.endswith(
            "USDT"
        ):


            results.append({

                "symbol": symbol,

                "change": change

            })



    results.sort(

        key=lambda x: x["change"]

    )


    return results[:limit]






def get_reversal_candidates():



    gainers = get_top_gainers(
        50
    )


    losers = get_top_losers(
        50
    )



    candidates = []



    for item in gainers:


        candidates.append({

            "symbol": item["symbol"],

            "type": "PUMP",

            "change": item["change"]

        })



    for item in losers:


        candidates.append({

            "symbol": item["symbol"],

            "type": "DUMP",

            "change": item["change"]

        })



    return candidates