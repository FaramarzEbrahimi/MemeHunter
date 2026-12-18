# ============================================================
# MEMEHUNTER AI V2
# BTC MARKET FILTER ENGINE V1
# ============================================================


def analyze_btc(indicators):


    result = {


        "market": "NEUTRAL",


        "score": 0,


        "reasons": []

    }



    rsi = indicators.get(
        "rsi",
        50
    )


    trend = indicators.get(
        "ema_trend"
    )



    # ========================================================
    # BTC Trend
    # ========================================================


    if trend == "BULLISH":


        result["market"] = "BULLISH"


        result["score"] += 15


        result["reasons"].append(
            "BTC Bullish Trend"
        )



    elif trend == "BEARISH":


        result["market"] = "BEARISH"


        result["score"] -= 15


        result["reasons"].append(
            "BTC Bearish Trend"
        )



    # ========================================================
    # BTC RSI
    # ========================================================


    if rsi > 70:


        result["score"] -= 10


        result["reasons"].append(
            "BTC Overbought"
        )



    elif rsi < 30:


        result["score"] += 10


        result["reasons"].append(
            "BTC Oversold"
        )



    return result