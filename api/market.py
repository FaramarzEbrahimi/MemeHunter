# ============================================================
# MemeHunter V7.5
# Market Data Engine
#
# Binance Klines
# 24H
# 15M
# 3M   # ← تغییر از 5M به 3M
# 1M
#
# FIXED: Changed 5M to 3M for faster detection
# ============================================================


from api.binance_client import safe_request



# ============================================================
# GET KLINES
# ============================================================


def get_klines(
        symbol,
        interval,
        limit=50
):


    endpoint = "/fapi/v1/klines"


    params = {

        "symbol": symbol,

        "interval": interval,

        "limit": limit

    }


    data = safe_request(

        endpoint,

        params

    )


    if not data:

        return []


    return data



# ============================================================
# CHANGE CALCULATOR
# ============================================================


def calculate_change(candles):


    try:


        if len(candles) < 2:

            return 0



        first = float(candles[0][4])

        last = float(candles[-1][4])


        if first == 0:

            return 0



        return round(

            ((last-first)/first)*100,

            3

        )


    except Exception:


        return 0



# ============================================================
# MARKET CHANGES
# ============================================================


def get_market_changes(symbol):


    result = {


        "24h":0,

        "15m":0,

        "3m":0,   # ← تغییر از 5m به 3m

        "1m":0

    }



    try:

        data = get_klines(

            symbol,

            "1h",

            24

        )


        result["24h"] = calculate_change(data)



    except Exception:

        pass



    try:

        data = get_klines(

            symbol,

            "15m",

            10

        )


        result["15m"] = calculate_change(data)



    except Exception:

        pass



    try:

        data = get_klines(

            symbol,

            "3m",   # ← تغییر از 5m به 3m

            10

        )


        result["3m"] = calculate_change(data)   # ← تغییر از 5m به 3m



    except Exception:

        pass



    try:

        data = get_klines(

            symbol,

            "1m",

            10

        )


        result["1m"] = calculate_change(data)



    except Exception:

        pass



    return result