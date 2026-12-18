# ============================================================
# MEMEHUNTER V9
# SMART MONEY FILTER V4
#
# FINAL SAFE FILTER LAYER
#
# Compatible:
# - smart_money_engine
# - smart_money_adapter
#
# Features:
# - BOS
# - CHoCH
# - Liquidity Sweep
# - Order Block
# - FVG
# - Conflict Detection
#
# RULES:
# - No architecture change
# - No Hunter Score modification
# - Confirmation layer only
# ============================================================



# ============================================================
# HELPERS
# ============================================================


def clamp(value, minimum, maximum):

    return max(
        minimum,
        min(maximum, value)
    )




def safe_list(value):

    if isinstance(value, list):

        return value


    if isinstance(value, dict):

        return [value]


    return []




# ============================================================
# STRUCTURE EVALUATION
# ============================================================


def evaluate_structure(structure):


    score = 0

    direction = "NEUTRAL"



    if not isinstance(
        structure,
        dict
    ):

        return score, direction




    trend = structure.get(

        "trend",

        "NEUTRAL"

    )



    bos = structure.get(

        "bos",

        False

    )


    choch = structure.get(

        "choch",

        False

    )




    if trend == "BULLISH":

        direction = "LONG"

        score += 15



    elif trend == "BEARISH":

        direction = "SHORT"

        score += 15




    if bos:

        score += 15



    elif choch:

        score += 5




    return clamp(
        score,
        0,
        30
    ), direction




# ============================================================
# LIQUIDITY SWEEP
# ============================================================


def evaluate_liquidity(sweep):


    score = 0

    direction = "NEUTRAL"



    if not isinstance(
        sweep,
        dict
    ):

        return score, direction





    if sweep.get(

        "sweep",

        False

    ):


        score += 15



        sweep_type = sweep.get(

            "type"

        )



        if sweep_type == "SELL_SIDE_SWEEP":


            direction = "LONG"



        elif sweep_type == "BUY_SIDE_SWEEP":


            direction = "SHORT"





    return clamp(
        score,
        0,
        20
    ), direction




# ============================================================
# ORDER BLOCK
# ============================================================


def evaluate_order_block(order_block):


    score = 0

    direction = "NEUTRAL"



    if not isinstance(
        order_block,
        dict
    ):

        return score, direction





    bullish = safe_list(

        order_block.get(

            "bullish"

        )

    )



    bearish = safe_list(

        order_block.get(

            "bearish"

        )

    )




    bull_count = len(bullish)

    bear_count = len(bearish)





    if bull_count > bear_count:


        direction = "LONG"

        score += 10



    elif bear_count > bull_count:


        direction = "SHORT"

        score += 10





    strength = max(

        bull_count,

        bear_count

    )



    if strength >= 3:

        score += 5



    if strength >= 8:

        score += 5





    return clamp(
        score,
        0,
        20
    ), direction




# ============================================================
# FAIR VALUE GAP
# ============================================================


def evaluate_fvg(fvg):


    score = 0

    direction = "NEUTRAL"



    if not isinstance(
        fvg,
        dict
    ):

        return score, direction





    bullish = safe_list(

        fvg.get(

            "bullish"

        )

    )



    bearish = safe_list(

        fvg.get(

            "bearish"

        )

    )




    bull_count = len(bullish)

    bear_count = len(bearish)





    if bull_count > bear_count:


        direction = "LONG"

        score += 8



    elif bear_count > bull_count:


        direction = "SHORT"

        score += 8






    if max(

        bull_count,

        bear_count

    ) >= 5:


        score += 7





    return clamp(
        score,
        0,
        15
    ), direction




# ============================================================
# DIRECTION MERGER
# ============================================================


def merge_direction(votes):


    long_votes = votes.count(

        "LONG"

    )


    short_votes = votes.count(

        "SHORT"

    )



    if long_votes > short_votes:

        return "LONG"



    elif short_votes > long_votes:

        return "SHORT"



    return "NEUTRAL"




# ============================================================
# MAIN FILTER
# ============================================================


def analyze_smart_money_filter(

        structure,

        sweep,

        order_block,

        fvg

):


    structure_score, sd = evaluate_structure(

        structure

    )


    liquidity_score, ld = evaluate_liquidity(

        sweep

    )


    ob_score, od = evaluate_order_block(

        order_block

    )


    fvg_score, fd = evaluate_fvg(

        fvg

    )




    directions = [

        sd,

        ld,

        od,

        fd

    ]



    direction = merge_direction(

        directions

    )




    score = (

        structure_score

        +

        liquidity_score

        +

        ob_score

        +

        fvg_score

    )




    active = [

        x for x in directions

        if x != "NEUTRAL"

    ]




    conflict = False




    if len(set(active)) > 1:


        conflict = True

        score -= 10




    elif len(active) >= 3:


        score += 15





    score = clamp(

        score,

        0,

        100

    )






    if score >= 75:

        quality = "HIGH"



    elif score >= 55:

        quality = "MEDIUM"



    else:

        quality = "LOW"







    signals = []




    if sd == "LONG":

        signals.append(

            "BULLISH_STRUCTURE"

        )


    elif sd == "SHORT":

        signals.append(

            "BEARISH_STRUCTURE"

        )





    if od == "LONG":

        signals.append(

            "BULLISH_ORDER_BLOCK"

        )


    elif od == "SHORT":

        signals.append(

            "BEARISH_ORDER_BLOCK"

        )





    if fd == "LONG":

        signals.append(

            "BULLISH_FVG"

        )


    elif fd == "SHORT":

        signals.append(

            "BEARISH_FVG"

        )





    if ld == "LONG":

        signals.append(

            "SELL_SIDE_SWEEP"

        )


    elif ld == "SHORT":

        signals.append(

            "BUY_SIDE_SWEEP"

        )







    return {


        "smart_money_score":

            round(
                score,
                2
            ),



        "direction":

            direction,



        "quality":

            quality,



        "conflict":

            conflict,



        "signals":

            signals,



        "structure_score":

            structure_score,



        "liquidity_score":

            liquidity_score,



        "order_block_score":

            ob_score,



        "fvg_score":

            fvg_score

    }