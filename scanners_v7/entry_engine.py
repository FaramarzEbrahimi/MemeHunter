# ============================================================
# MEMEHUNTER V7.4
# SMART ENTRY ENGINE
# PART 1 / 4
# ============================================================

from statistics import mean


# ============================================================
# ATR
# ============================================================

def calculate_atr(klines):

    if not klines:
        return 0

    trs = []

    previous_close = None

    for candle in klines:

        high = float(candle["high"])
        low = float(candle["low"])
        close = float(candle["close"])

        if previous_close is None:

            tr = high - low

        else:

            tr = max(

                high - low,

                abs(high - previous_close),

                abs(low - previous_close)

            )

        trs.append(tr)

        previous_close = close

    if not trs:
        return 0

    return mean(trs)


# ============================================================
# CURRENT PRICE
# ============================================================

def current_price(klines):

    if not klines:
        return 0

    return float(klines[-1]["close"])


# ============================================================
# SWING HIGH
# ============================================================

def swing_high(klines):

    if not klines:
        return 0

    return max(

        float(c["high"])

        for c in klines

    )


# ============================================================
# SWING LOW
# ============================================================

def swing_low(klines):

    if not klines:
        return 0

    return min(

        float(c["low"])

        for c in klines

    )


# ============================================================
# RESISTANCE
# ============================================================

def resistance(klines):

    return swing_high(klines)


# ============================================================
# SUPPORT
# ============================================================

def support(klines):

    return swing_low(klines)
# ============================================================
# MEMEHUNTER V7.4
# SMART ENTRY ENGINE
# PART 2 / 4
# ============================================================


# ============================================================
# MARKET STRUCTURE
# ============================================================

def market_structure(klines):

    if len(klines) < 10:

        return "NO DATA"

    closes = [

        float(c["close"])

        for c in klines

    ]

    ema_fast = mean(closes[-5:])

    ema_slow = mean(closes[-10:])

    if ema_fast > ema_slow:

        return "UPTREND"

    elif ema_fast < ema_slow:

        return "DOWNTREND"

    return "RANGE"


# ============================================================
# ENTRY ZONE
# ============================================================

def build_entry_zone(

    side,

    support_price,

    resistance_price,

    atr

):

    if side == "SHORT":

        high = resistance_price

        low = resistance_price - atr * 0.50

    else:

        low = support_price

        high = support_price + atr * 0.50

    # جلوگیری از برعکس شدن محدوده
    if low > high:

        low, high = high, low

    return {

        "low": round(low, 8),

        "high": round(high, 8)

    }


# ============================================================
# DISTANCE TO RESISTANCE
# ============================================================

def distance_to_resistance(

    price,

    resistance_price

):

    if resistance_price == 0:

        return 999

    return abs(

        resistance_price - price

    )


# ============================================================
# DISTANCE TO SUPPORT
# ============================================================

def distance_to_support(

    price,

    support_price

):

    if support_price == 0:

        return 999

    return abs(

        price - support_price

    )
# ============================================================
# MEMEHUNTER V7.4
# SMART ENTRY ENGINE
# PART 3 / 4
# ============================================================


# ============================================================
# ENTRY CONFIRMATION
# ============================================================

def evaluate_entry(

    side,

    current,

    support_price,

    resistance_price,

    atr,

    structure

):

    confirmed = False

    quality = "LOW"

    confirm_reason = None

    reject_reason = None


    # --------------------------------------------------------
    # SHORT
    # --------------------------------------------------------

    if side == "SHORT":

        distance = resistance_price - current

        if distance < 0:

            reject_reason = "Already above resistance"

        elif distance <= atr * 0.50:

            if structure == "DOWNTREND":

                confirmed = True

                quality = "HIGH"

                confirm_reason = "Retest resistance confirmed"

            else:

                quality = "MEDIUM"

                reject_reason = "Trend not bearish"

        elif distance <= atr:

            quality = "MEDIUM"

            reject_reason = "Far from resistance"

        else:

            quality = "LOW"

            reject_reason = "Price too far from resistance"


    # --------------------------------------------------------
    # LONG
    # --------------------------------------------------------

    else:

        distance = current - support_price

        if distance < 0:

            reject_reason = "Already below support"

        elif distance <= atr * 0.50:

            if structure == "UPTREND":

                confirmed = True

                quality = "HIGH"

                confirm_reason = "Retest support confirmed"

            else:

                quality = "MEDIUM"

                reject_reason = "Trend not bullish"

        elif distance <= atr:

            quality = "MEDIUM"

            reject_reason = "Far from support"

        else:

            quality = "LOW"

            reject_reason = "Price too far from support"


    return {

        "confirmed": confirmed,

        "entry_quality": quality,

        "confirm_reason": confirm_reason,

        "reject_reason": reject_reason

    }
# ============================================================
# MEMEHUNTER V7.4
# SMART ENTRY ENGINE
# PART 4 / 4
# ============================================================


def calculate_entry_plan(

    symbol,

    side,

    klines

):

    # --------------------------------------------------------
    # NO DATA
    # --------------------------------------------------------

    if not klines:

        return {

            "symbol": symbol,

            "side": side,

            "entry_zone": {

                "low": 0,

                "high": 0

            },

            "current_price": 0,

            "support": 0,

            "resistance": 0,

            "atr": 0,

            "market_structure": "NO DATA",

            "confirmed": False,

            "confirm_reason": None,

            "reject_reason": "No Kline Data",

            "entry_quality": "LOW"

        }


    # --------------------------------------------------------
    # CALCULATIONS
    # --------------------------------------------------------

    price = current_price(klines)

    atr = calculate_atr(klines)

    sup = support(klines)

    res = resistance(klines)

    structure = market_structure(klines)

    zone = build_entry_zone(

        side,

        sup,

        res,

        atr

    )

    evaluation = evaluate_entry(

        side,

        price,

        sup,

        res,

        atr,

        structure

    )


    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    return {

        "symbol": symbol,

        "side": side,

        "entry_zone": zone,

        "current_price": round(price, 8),

        "support": round(sup, 8),

        "resistance": round(res, 8),

        "atr": round(atr, 8),

        "market_structure": structure,

        "confirmed": evaluation["confirmed"],

        "confirm_reason": evaluation["confirm_reason"],

        "reject_reason": evaluation["reject_reason"],

        "entry_quality": evaluation["entry_quality"]

    }