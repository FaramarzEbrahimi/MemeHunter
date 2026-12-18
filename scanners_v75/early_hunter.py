# ============================================================
# MEMEHUNTER V8.9
# EARLY HUNTER ENGINE
#
# Purpose:
# Detect early reversal opportunities
#
# LONG:
# Oversold dump exhaustion
#
# SHORT:
# Pump exhaustion
#
# Does NOT override main engine
# Adds confirmation layer only
# ============================================================



def safe_float(value):

    try:
        return float(value or 0)

    except:

        return 0




# ============================================================
# PUMP EXHAUSTION DETECTION
# ============================================================


def detect_pump_exhaustion(data):


    score = 0

    reasons = []



    momentum = data.get(
        "momentum",
        {}
    )


    change_24h = safe_float(
        momentum.get(
            "24h",
            0
        )
    )


    change_15m = safe_float(
        momentum.get(
            "15m",
            0
        )
    )


    change_5m = safe_float(
        momentum.get(
            "5m",
            0
        )
    )



    volume = data.get(
        "volume",
        {}
    )



    acceleration = safe_float(
        volume.get(
            "acceleration",
            0
        )
    )



    # -----------------------------
    # Strong pump
    # -----------------------------


    if change_24h >= 20:

        score += 30

        reasons.append(
            "Strong 24H pump"
        )



    elif change_24h >= 10:

        score += 15



    # -----------------------------
    # Momentum weakening
    # -----------------------------


    if change_5m < change_15m:

        score += 25

        reasons.append(
            "5M momentum fading"
        )



    # -----------------------------
    # Volume exhaustion
    # -----------------------------


    if acceleration < 0:

        score += 20

        reasons.append(
            "Volume acceleration dropping"
        )



    # -----------------------------
    # Over extension
    # -----------------------------


    if change_15m >= 5:

        score += 15

        reasons.append(
            "Short term extension"
        )



    return {

        "score": min(score,100),

        "direction":"SHORT",

        "reasons":reasons

    }





# ============================================================
# DUMP EXHAUSTION DETECTION
# ============================================================


def detect_dump_exhaustion(data):


    score = 0

    reasons = []



    momentum = data.get(
        "momentum",
        {}
    )


    change_24h = safe_float(
        momentum.get(
            "24h",
            0
        )
    )


    change_15m = safe_float(
        momentum.get(
            "15m",
            0
        )
    )


    change_5m = safe_float(
        momentum.get(
            "5m",
            0
        )
    )



    volume = data.get(
        "volume",
        {}
    )



    acceleration = safe_float(
        volume.get(
            "acceleration",
            0
        )
    )



    # -----------------------------
    # Heavy dump
    # -----------------------------


    if change_24h <= -20:

        score += 30

        reasons.append(
            "Heavy dump"
        )


    elif change_24h <= -10:

        score += 15



    # -----------------------------
    # Selling pressure fading
    # -----------------------------


    if change_5m > change_15m:

        score += 25

        reasons.append(
            "Selling pressure fading"
        )



    # -----------------------------
    # Volume recovery
    # -----------------------------


    if acceleration > 0:

        score += 20

        reasons.append(
            "Volume recovery"
        )



    # -----------------------------
    # Short term recovery
    # -----------------------------


    if change_5m > 0:

        score += 15

        reasons.append(
            "5M reversal attempt"
        )



    return {


        "score":min(score,100),


        "direction":"LONG",


        "reasons":reasons


    }





# ============================================================
# MAIN EARLY HUNTER
# ============================================================


def calculate_early_hunter(

        data,

        market_structure=None,

        derivatives=None

):


    try:


        pump = detect_pump_exhaustion(

            data

        )


        dump = detect_dump_exhaustion(

            data

        )



        if pump["score"] > dump["score"]:


            result = pump



        else:


            result = dump




        # فقط سیگنال های قابل توجه


        if result["score"] < 40:


            return {


                "signal":"NONE",

                "score":result["score"],

                "direction":"NEUTRAL",

                "reasons":[]


            }




        return {


            "signal":"EARLY",

            "score":result["score"],

            "direction":result["direction"],

            "reasons":result["reasons"]


        }



    except Exception as e:


        print(

            "EARLY HUNTER ERROR:",

            e

        )


        return {


            "signal":"NONE",

            "score":0,

            "direction":"NEUTRAL",

            "reasons":[]


        }