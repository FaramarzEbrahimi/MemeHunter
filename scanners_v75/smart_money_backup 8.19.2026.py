# ============================================================
# MEMEHUNTER V9
# SMART MONEY ENGINE V4
#
# FINAL SAFE ENGINE
#
# Features:
# - BOS
# - CHoCH
# - Liquidity Zones
# - Liquidity Sweep
# - Order Block
# - Fair Value Gap
#
# Compatible:
# - smart_money_filter
# - smart_money_adapter
# - smart_money_quality_engine
#
# RULES:
# - No architecture change
# - No Hunter Score change
# - Confirmation layer only
# ============================================================


from api.binance_client import get_klines




# ============================================================
# SAFE HELPERS
# ============================================================


def safe_float(value, default=0):

    try:

        return float(value)

    except:

        return default




def fetch_klines(

        symbol,

        interval="5m",

        limit=100

):

    try:


        if not symbol:

            return []



        data = get_klines(

            symbol=symbol,

            interval=interval,

            limit=limit

        )


        if not isinstance(

            data,

            list

        ):

            return []



        return data



    except Exception as e:


        print(

            "SMART MONEY FETCH ERROR:",

            e

        )


        return []





# ============================================================
# SWING DETECTION
# ============================================================


def detect_swings(

        highs,

        lows

):


    swing_highs = []

    swing_lows = []



    for i in range(

            2,

            len(highs)-2

    ):



        if (

            highs[i] > highs[i-1]

            and

            highs[i] > highs[i+1]

        ):


            swing_highs.append({

                "index":

                    i,


                "price":

                    highs[i]

            })





        if (

            lows[i] < lows[i-1]

            and

            lows[i] < lows[i+1]

        ):


            swing_lows.append({

                "index":

                    i,


                "price":

                    lows[i]

            })




    return swing_highs, swing_lows





# ============================================================
# STRUCTURE ENGINE
# ============================================================


def analyze_structure(

        highs,

        lows,

        closes

):


    trend = "NEUTRAL"

    bos = False

    choch = False



    if len(closes) < 20:


        return {

            "trend":

                trend,

            "bos":

                bos,

            "choch":

                choch

        }




    previous_high = max(

        highs[:-5]

    )


    previous_low = min(

        lows[:-5]

    )





    if closes[-1] > previous_high:


        trend = "BULLISH"

        bos = True




    elif closes[-1] < previous_low:


        trend = "BEARISH"

        bos = True





    elif closes[-1] > closes[-10]:


        trend = "BULLISH"

        choch = True




    elif closes[-1] < closes[-10]:


        trend = "BEARISH"

        choch = True





    return {


        "trend":

            trend,


        "bos":

            bos,


        "choch":

            choch

    }





# ============================================================
# LIQUIDITY SWEEP
# ============================================================


def detect_sweep(

        highs,

        lows,

        closes,

        swing_highs,

        swing_lows

):


    result = {


        "sweep":

            False,


        "type":

            None,


        "price":

            None

    }





    if swing_lows:


        level = swing_lows[-1]["price"]



        if (

            lows[-1] < level

            and

            closes[-1] > level

        ):


            return {


                "sweep":

                    True,


                "type":

                    "SELL_SIDE_SWEEP",


                "price":

                    lows[-1]

            }







    if swing_highs:


        level = swing_highs[-1]["price"]



        if (

            highs[-1] > level

            and

            closes[-1] < level

        ):


            return {


                "sweep":

                    True,


                "type":

                    "BUY_SIDE_SWEEP",


                "price":

                    highs[-1]

            }





    return result# ============================================================
# ORDER BLOCK DETECTION
# ============================================================


def detect_order_blocks(

        opens,

        highs,

        lows,

        closes

):


    bullish = []

    bearish = []



    for i in range(

            len(closes)-2,

            1,

            -1

    ):



        # Bullish Order Block

        if (

            closes[i] < opens[i]

            and

            closes[i+1] > highs[i]

        ):


            bullish.append({

                "index":

                    i,


                "high":

                    highs[i],


                "low":

                    lows[i]

            })


            break





        # Bearish Order Block

        if (

            closes[i] > opens[i]

            and

            closes[i+1] < lows[i]

        ):


            bearish.append({

                "index":

                    i,


                "high":

                    highs[i],


                "low":

                    lows[i]

            })


            break





    return {


        "bullish":

            bullish,


        "bearish":

            bearish

    }





# ============================================================
# FAIR VALUE GAP
# ============================================================


def detect_fvg(

        highs,

        lows,

        closes

):


    bullish = []

    bearish = []



    for i in range(

            len(closes)-1,

            2,

            -1

    ):



        # Bullish FVG

        if lows[i] > highs[i-2]:


            bullish.append({

                "index":

                    i,


                "top":

                    lows[i],


                "bottom":

                    highs[i-2]

            })


            break





        # Bearish FVG

        if highs[i] < lows[i-2]:


            bearish.append({

                "index":

                    i,


                "top":

                    lows[i-2],


                "bottom":

                    highs[i]

            })


            break





    return {


        "bullish":

            bullish,


        "bearish":

            bearish

    }





# ============================================================
# MAIN SMART MONEY ENGINE
# ============================================================


def analyze_smart_money(

        symbol=None,

        interval="5m",

        limit=100,

        klines=None

):


    try:



        if klines is None:


            klines = fetch_klines(

                symbol,

                interval,

                limit

            )





        if not klines:


            return {


                "error":

                    "NO_DATA"

            }





        opens = []

        highs = []

        lows = []

        closes = []





        for candle in klines:



            opens.append(

                safe_float(

                    candle[1]

                )

            )


            highs.append(

                safe_float(

                    candle[2]

                )

            )


            lows.append(

                safe_float(

                    candle[3]

                )

            )


            closes.append(

                safe_float(

                    candle[4]

                )

            )





        if len(closes) < 20:


            return {


                "error":

                    "INSUFFICIENT_DATA"

            }





        swing_highs, swing_lows = detect_swings(

            highs,

            lows

        )





        structure = analyze_structure(

            highs,

            lows,

            closes

        )





        liquidity = {


            "high_liquidity":

                [

                    x["price"]

                    for x in swing_highs

                ],



            "low_liquidity":

                [

                    x["price"]

                    for x in swing_lows

                ]

        }





        sweep = detect_sweep(

            highs,

            lows,

            closes,

            swing_highs,

            swing_lows

        )





        order_block = detect_order_blocks(

            opens,

            highs,

            lows,

            closes

        )





        fvg = detect_fvg(

            highs,

            lows,

            closes

        )





        score = 0

        reasons = []





        if structure["bos"]:


            score += 25


            reasons.append(

                "BOS_CONFIRMED"

            )





        if structure["choch"]:


            score += 15


            reasons.append(

                "CHoCH_CONFIRMED"

            )





        if sweep["sweep"]:


            score += 25


            reasons.append(

                sweep["type"]

            )





        if order_block["bullish"]:


            score += 15


            reasons.append(

                "BULLISH_ORDER_BLOCK"

            )





        if order_block["bearish"]:


            score += 15


            reasons.append(

                "BEARISH_ORDER_BLOCK"

            )





        if fvg["bullish"]:


            score += 10


            reasons.append(

                "BULLISH_FVG"

            )





        if fvg["bearish"]:


            score += 10


            reasons.append(

                "BEARISH_FVG"

            )





        score = min(

            score,

            100

        )





        bias = "NEUTRAL"



        if structure["trend"] == "BULLISH":


            bias = "LONG"




        elif structure["trend"] == "BEARISH":


            bias = "SHORT"






        return {


            "symbol":

                symbol,



            "interval":

                interval,



            "bias":

                bias,



            "smart_money_score":

                score,



            "confidence":

                score,



            "smart_money_reasons":

                reasons,



            "structure":

                structure,



            "liquidity":

                liquidity,



            "sweep":

                sweep,



            "order_block":

                order_block,



            "fvg":

                fvg

        }





    except Exception as e:


        return {


            "error":

                str(e)

        }