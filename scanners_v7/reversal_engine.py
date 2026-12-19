# ============================================================
# MEMEHUNTER V7.5
# MARKET STRUCTURE ENGINE
#
# 24H Trend + 15M Context + 5M Reversal + 1M Trigger
#
# Weight: 70%
#
# ============================================================


import requests_compat as requests

from config import BINANCE_FUTURES_URL



# ============================================================
# GET KLINES
# ============================================================

def get_klines(symbol, interval, limit=20):

    try:

        url = (
            BINANCE_FUTURES_URL
            +
            "/fapi/v1/klines"
        )


        response = requests.get(

            url,

            params={

                "symbol": symbol,
                "interval": interval,
                "limit": limit

            },

            timeout=5

        )


        data = response.json()


        closes = []


        for candle in data:

            closes.append(
                float(candle[4])
            )


        return closes


    except Exception as e:


        print(
            "MARKET STRUCTURE KLINE ERROR:",
            symbol,
            e
        )


        return []



# ============================================================
# GET 24H CHANGE
# ============================================================

def get_24h_change(symbol):

    try:

        url = (

            BINANCE_FUTURES_URL

            +

            "/fapi/v1/ticker/24hr"

        )


        response = requests.get(

            url,

            params={

                "symbol": symbol

            },

            timeout=5

        )


        data = response.json()


        return float(

            data.get(

                "priceChangePercent",

                0

            )

        )


    except Exception:


        return 0



# ============================================================
# PRICE CHANGE %
# ============================================================

def calculate_change(prices):


    if len(prices) < 2:

        return 0


    return (

        (

            prices[-1]

            -

            prices[0]

        )

        /

        prices[0]

    ) * 100



# ============================================================
# CONTINUOUS SCORE ENGINE
# ============================================================

def continuous_score(
        value,
        levels,
        max_score
):


    score = 0


    for threshold, points in levels:


        if value <= threshold:

            score = points


    return min(
        score,
        max_score
    )



# ============================================================
# MARKET STRUCTURE SCORE
# ============================================================

def calculate_reversal_score(symbol):


    long_score = 0
    short_score = 0


    long_reasons = []
    short_reasons = []


    structure = {}



    # ========================================================
    # DATA
    # ========================================================


    change_24h = get_24h_change(symbol)



    candles_15m = get_klines(
        symbol,
        "15m",
        5
    )


    candles_5m = get_klines(
        symbol,
        "5m",
        5
    )


    candles_1m = get_klines(
        symbol,
        "1m",
        5
    )



    change_15m = calculate_change(
        candles_15m
    )


    change_5m = calculate_change(
        candles_5m
    )


    change_1m = calculate_change(
        candles_1m
    )



    # ========================================================
    # SHORT STRUCTURE
    #
    # 24H UP
    # 15M UP
    # 5M DOWN
    # 1M DOWN
    #
    # ========================================================


    # 24H TREND (20)

    if change_24h > 0:

        score = min(

            20,

            max(

                0,

                (change_24h / 50) * 20

            )

        )


        short_score += int(score)


        if score > 0:

            short_reasons.append(

                f"24H Pump {round(change_24h,2)}%"

            )


    structure["24h_short"] = round(
        min(max((change_24h / 50) * 20,0),20),
        1
    )



    # 15M CONTEXT (10)

    if change_15m > 0:


        score = min(

            10,

            max(

                0,

                (change_15m / 3) * 10

            )

        )


        short_score += int(score)


        if score > 0:

            short_reasons.append(

                f"15M Trend {round(change_15m,2)}%"

            )


    structure["15m_short"] = round(
        min(max((change_15m / 3)*10,0),10),
        1
    )



    # 5M REVERSAL (20)

    if change_5m < 0:


        score = min(

            20,

            abs(change_5m / 3) * 20

        )


        short_score += int(score)


        if score > 0:

            short_reasons.append(

                f"5M Reversal {round(change_5m,2)}%"

            )


    structure["5m_short"] = round(
        min(abs(change_5m/3)*20,20),
        1
    )



    # 1M TRIGGER (20)

    if change_1m < 0:


        score = min(

            20,

            abs(change_1m / 1.5) * 20

        )


        short_score += int(score)


        if score > 0:

            short_reasons.append(

                f"1M Trigger {round(change_1m,2)}%"

            )


    structure["1m_short"] = round(
        min(abs(change_1m/1.5)*20,20),
        1
    )



    # ========================================================
    # LONG STRUCTURE
    #
    # 24H DOWN
    # 15M DOWN
    # 5M UP
    # 1M UP
    #
    # ========================================================


    if change_24h < 0:


        score = min(

            20,

            abs(change_24h / 50) * 20

        )


        long_score += int(score)


        long_reasons.append(

            f"24H Dump {round(change_24h,2)}%"

        )



    if change_15m < 0:


        score = min(

            10,

            abs(change_15m / 3) * 10

        )


        long_score += int(score)


        long_reasons.append(

            f"15M Weakness {round(change_15m,2)}%"

        )



    if change_5m > 0:


        score = min(

            20,

            (change_5m / 3) * 20

        )


        long_score += int(score)


        long_reasons.append(

            f"5M Recovery {round(change_5m,2)}%"

        )



    if change_1m > 0:


        score = min(

            20,

            (change_1m / 1.5) * 20

        )


        long_score += int(score)


        long_reasons.append(

            f"1M Trigger {round(change_1m,2)}%"

        )



    # ========================================================
    # RESULT
    # ========================================================


    return {


        "symbol":

            symbol,


        "change_24h":

            round(change_24h,2),


        "change_15m":

            round(change_15m,2),


        "change_5m":

            round(change_5m,2),


        "change_1m":

            round(change_1m,2),



        "long_score":

            min(long_score,70),



        "short_score":

            min(short_score,70),



        "long_reasons":

            long_reasons,



        "short_reasons":

            short_reasons,



        "structure":

            structure


    }