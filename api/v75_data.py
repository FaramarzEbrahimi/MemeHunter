# ============================================================
# MEMEHUNTER V7.5
# V75 DATA ADAPTER
#
# SPEED OPTIMIZED VERSION
#
# Uses:
# - Cache Layer
# - Reduced Binance Requests
# - Shared Candle Data
#
# FIXED: Changed 5M to 3M for faster detection
# ============================================================


from api.open_interest import get_open_interest
from api.funding import get_funding
from api.volume import get_volume_data
from api.klines import get_klines

from api.cache import cached_call



# ============================================================
# Change Calculator
# ============================================================


def calculate_change(candles):

    if not candles or len(candles) < 2:

        return 0.0


    try:

        first = float(candles[0][4])

        last = float(candles[-1][4])


        if first == 0:

            return 0.0


        return round(

            ((last - first) / first) * 100,

            3

        )


    except:

        return 0.0




# ============================================================
# ATR Calculator
# ============================================================


def calculate_atr(
        candles,
        period=14
):


    if not candles or len(candles) < period + 1:

        return 0.0


    try:

        trs = []


        for i in range(1, len(candles)):


            high = float(candles[i][2])

            low = float(candles[i][3])

            prev_close = float(candles[i-1][4])


            tr = max(

                high - low,

                abs(high - prev_close),

                abs(low - prev_close)

            )


            trs.append(tr)



        atr = sum(trs[-period:]) / period


        return round(atr,8)



    except:

        return 0.0




# ============================================================
# Cached Kline Loader
# ============================================================


def get_cached_klines(
        symbol,
        interval,
        limit
):


    key = (

        f"KLINE_{symbol}_"
        f"{interval}_"
        f"{limit}"

    )


    return cached_call(

        key,

        get_klines,

        symbol,

        interval,

        limit

    )






# ============================================================
# Main Data Layer
# ============================================================


def get_v75_market_data(symbol):


    try:


        # ------------------------------------------------
        # CANDLES
        # ------------------------------------------------


        candles_1d = get_cached_klines(

            symbol,

            "1d",

            2

        )


        candles_15m = get_cached_klines(

            symbol,

            "15m",

            4

        )


        candles_3m = get_cached_klines(   # ← تغییر از 5m به 3m

            symbol,

            "3m",   # ← تغییر از 5m به 3m

            50

        )


        candles_1m = get_cached_klines(

            symbol,

            "1m",

            5

        )




        # ------------------------------------------------
        # MOMENTUM
        # ------------------------------------------------


        momentum = {


            "24h":

                calculate_change(
                    candles_1d
                ),


            "15m":

                calculate_change(
                    candles_15m
                ),


            "3m":   # ← تغییر از 5m به 3m

                calculate_change(
                    candles_3m[-4:]
                ),


            "1m":

                calculate_change(
                    candles_1m
                )

        }






        # ------------------------------------------------
        # ATR
        # ------------------------------------------------


        atr = calculate_atr(

            candles_3m   # ← تغییر از 5m به 3m

        )






        # ------------------------------------------------
        # Open Interest
        # ------------------------------------------------


        oi_data = cached_call(

            f"OI_{symbol}",

            get_open_interest,

            symbol

        )


        if not isinstance(oi_data,dict):

            oi_data = {}






        # ------------------------------------------------
        # Funding
        # ------------------------------------------------


        funding = cached_call(

            f"FUNDING_{symbol}",

            get_funding,

            symbol

        )


        if isinstance(funding,dict):

            funding = funding.get(

                "funding",

                0

            )






        # ------------------------------------------------
        # Volume
        # ------------------------------------------------


        volume = cached_call(

            f"VOLUME_{symbol}",

            get_volume_data,

            symbol

        )


        if not volume:


            volume = {

                "volume_ratio":0,

                "acceleration":0

            }






        # ------------------------------------------------
        # Price
        # ------------------------------------------------


        price = 0


        if candles_3m:   # ← تغییر از 5m به 3m


            price = float(

                candles_3m[-1][4]   # ← تغییر از 5m به 3m

            )






        return {


            "symbol":

                symbol,


            "price":

                price,


            "atr":

                atr,


            "candles":

                candles_3m,   # ← تغییر از 5m به 3m



            "oi":

                oi_data.get(

                    "oi",

                    0

                ),


            "oi_change":

                oi_data.get(

                    "oi_change",

                    0

                ),


            "oi_momentum":

                oi_data.get(

                    "oi_momentum",

                    0

                ),



            "funding":

                funding,



            "volume":

                volume,



            "momentum":

                momentum


        }




    except Exception as e:


        print(

            "V75 DATA ERROR:",

            symbol,

            e

        )


        return None