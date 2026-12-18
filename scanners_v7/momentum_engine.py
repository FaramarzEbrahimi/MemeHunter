# ============================================================
# MEMEHUNTER V7
# MOMENTUM ENGINE
#
# Real Binance Kline Momentum
#
# Output:
# 24h
# 1h
# 15m
# 5m
# ============================================================


from api.klines import get_klines



def calculate_change(prices):

    if len(prices) < 2:
        return 0


    old = float(prices[0])
    new = float(prices[-1])


    if old == 0:
        return 0


    return round(
        ((new-old)/old)*100,
        3
    )




def get_close_prices(symbol, interval, limit=100):


    candles = get_klines(
        symbol,
        interval,
        limit
    )


    closes=[]


    for c in candles:

        closes.append(
            float(c[4])
        )


    return closes





def calculate_momentum(symbol):


    try:


        # 5 minute

        c5 = get_close_prices(
            symbol,
            "5m",
            20
        )


        # 15 minute

        c15 = get_close_prices(
            symbol,
            "15m",
            20
        )


        # 1 hour

        c1h = get_close_prices(
            symbol,
            "1h",
            20
        )


        # 24h approximation
        # 5m candles x 288

        c24 = get_close_prices(
            symbol,
            "5m",
            288
        )



        return {


            "24h":
                calculate_change(c24),


            "1h":
                calculate_change(c1h),


            "15m":
                calculate_change(c15),


            "5m":
                calculate_change(c5)

        }



    except Exception as e:


        print(
            "MOMENTUM ERROR:",
            symbol,
            e
        )


        return {

            "24h":0,
            "1h":0,
            "15m":0,
            "5m":0

        }