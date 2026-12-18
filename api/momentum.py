# ============================================================
# MEMEHUNTER V7.5
# Momentum Engine
#
# Stable Binance Client Version
#
# Timeframes:
# 24h
# 1h
# 15m
# 3m   # ← تغییر از 5m به 3m
#
# FIXED: Changed 5M to 3M for faster detection
# ============================================================


from api.binance_client import safe_request




# ============================================================
# Get Klines
# ============================================================


def get_klines(

        symbol,

        interval,

        limit=2

):


    try:


        data = safe_request(

            "/fapi/v1/klines",

            {

                "symbol": symbol,

                "interval": interval,

                "limit": limit

            },

            cache_key=f"klines_{interval}_{symbol}"

        )



        if not data:


            return []



        return data



    except Exception as e:


        print(

            "KLINE ERROR:",

            symbol,

            interval,

            e

        )


        return []






# ============================================================
# Calculate Change
# ============================================================


def calculate_change(data):


    try:


        if len(data) < 2:


            return 0



        first = float(

            data[0][4]

        )



        last = float(

            data[-1][4]

        )



        if first == 0:


            return 0



        change = (

            (last - first)

            /

            first

        ) * 100



        return round(

            change,

            3

        )



    except Exception:


        return 0






# ============================================================
# Momentum Main
# ============================================================


def get_momentum(symbol):


    result = {}



    # ========================================================
    # 24H
    # ========================================================


    k24 = get_klines(

        symbol,

        "1d",

        2

    )


    result["24h"] = calculate_change(

        k24

    )



    # ========================================================
    # 1H
    # ========================================================


    k1h = get_klines(

        symbol,

        "1h",

        2

    )


    result["1h"] = calculate_change(

        k1h

    )



    # ========================================================
    # 15M
    # ========================================================


    k15 = get_klines(

        symbol,

        "15m",

        2

    )


    result["15m"] = calculate_change(

        k15

    )



    # ========================================================
    # 3M   # ← تغییر از 5M به 3M
    # ========================================================


    k3 = get_klines(   # ← تغییر از 5m به 3m

        symbol,

        "3m",   # ← تغییر از 5m به 3m

        2

    )


    result["3m"] = calculate_change(   # ← تغییر از 5m به 3m

        k3

    )



    return result