# ============================================================
# MEMEHUNTER V8.9
# SMART MONEY QUALITY ENGINE V5.1
#
# FILE:
# scanners_v75/smart_money_quality.py
#
# SAFE PATCH
# NO ARCHITECTURE CHANGE
# ============================================================


# ============================================================
# SAFE HELPERS
# ============================================================


def safe_float(value):

    try:
        return float(value)

    except:
        return 0.0



def get_current_price(klines):

    try:

        if not klines:
            return 0


        return float(
            klines[-1][4]
        )


    except:

        return 0



def distance_percent(
        current,
        level
):

    if current <= 0 or level <= 0:
        return 999


    return abs(
        current - level
    ) / current * 100



# ============================================================
# ORDER BLOCK SELECTION
# ============================================================


def select_best_order_block(
        order_blocks,
        current_price,
        max_distance=3
):

    result = {

        "found": False,
        "type": None,
        "price": None,
        "distance": 999

    }


    if not isinstance(
        order_blocks,
        dict
    ):

        return result



    candidates = []



    for direction in (
        "bullish",
        "bearish"
    ):


        blocks = order_blocks.get(
            direction,
            []
        )


        if not isinstance(
            blocks,
            list
        ):

            continue



        for block in blocks:


            if not isinstance(
                block,
                dict
            ):

                continue



            high = safe_float(
                block.get("high")
            )


            low = safe_float(
                block.get("low")
            )



            if high <= 0 or low <= 0:

                continue



            midpoint = (
                high + low
            ) / 2



            dist = distance_percent(
                current_price,
                midpoint
            )



            if dist <= max_distance:


                candidates.append({

                    "found": True,

                    "type":
                        direction.upper(),

                    "price":
                        midpoint,

                    "distance":
                        dist,

                    "index":
                        block.get(
                            "index"
                        )

                })



    if not candidates:

        return result



    candidates.sort(
        key=lambda x:x["distance"]
    )


    return candidates[0]



# ============================================================
# FVG SELECTION
# ============================================================


def select_best_fvg(
        fvg,
        current_price,
        max_distance=3
):


    result = {

        "found": False,
        "type": None,
        "distance": 999

    }


    if not isinstance(
        fvg,
        dict
    ):

        return result



    candidates = []



    for direction in (
        "bullish",
        "bearish"
    ):


        zones = fvg.get(
            direction,
            []
        )


        if isinstance(
            zones,
            dict
        ):

            zones = [zones]



        if not isinstance(
            zones,
            list
        ):

            continue



        for zone in zones:


            if not isinstance(
                zone,
                dict
            ):

                continue



            top = safe_float(
                zone.get("top")
            )


            bottom = safe_float(
                zone.get("bottom")
            )



            if top <= 0 or bottom <= 0:

                continue



            midpoint = (
                top + bottom
            ) / 2



            dist = distance_percent(
                current_price,
                midpoint
            )



            if dist <= max_distance:


                candidates.append({

                    "found": True,

                    "type":
                        direction.upper(),

                    "top":
                        top,

                    "bottom":
                        bottom,

                    "distance":
                        dist,

                    "index":
                        zone.get(
                            "index"
                        )

                })



    if not candidates:

        return result



    candidates.sort(
        key=lambda x:x["distance"]
    )


    return candidates[0]



# ============================================================
# STRUCTURE SCORE
# ============================================================


def calculate_structure_score(
        structure
):


    bullish = 0
    bearish = 0

    reasons = []



    if not isinstance(
        structure,
        dict
    ):

        return (
            bullish,
            bearish,
            reasons
        )



    trend = structure.get(
        "trend"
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

        bullish += 15

        reasons.append(
            "BULLISH_STRUCTURE"
        )


    elif trend == "BEARISH":

        bearish += 15

        reasons.append(
            "BEARISH_STRUCTURE"
        )



    if bos:


        if trend == "BULLISH":

            bullish += 30

            reasons.append(
                "BULLISH_BOS"
            )


        elif trend == "BEARISH":

            bearish += 30

            reasons.append(
                "BEARISH_BOS"
            )



    if choch:


        if trend == "BULLISH":

            bullish += 10

            reasons.append(
                "BULLISH_CHOCH"
            )


        elif trend == "BEARISH":

            bearish += 10

            reasons.append(
                "BEARISH_CHOCH"
            )



    return (
        bullish,
        bearish,
        reasons
    )# ============================================================
# LIQUIDITY SCORE
# ============================================================


def calculate_liquidity_score(
        sweep
):


    bullish = 0
    bearish = 0

    reasons = []



    if not isinstance(
        sweep,
        dict
    ):

        return (
            bullish,
            bearish,
            reasons
        )



    if not sweep.get(
        "sweep",
        False
    ):

        return (
            bullish,
            bearish,
            reasons
        )



    sweep_type = sweep.get(
        "type"
    )



    if sweep_type == "SELL_SIDE_SWEEP":


        bullish += 25

        reasons.append(
            "SELL_SIDE_SWEEP"
        )



    elif sweep_type == "BUY_SIDE_SWEEP":


        bearish += 25

        reasons.append(
            "BUY_SIDE_SWEEP"
        )



    return (
        bullish,
        bearish,
        reasons
    )



# ============================================================
# ZONE SCORE
# ============================================================


def calculate_zone_score(
        order_block,
        fvg
):


    bullish = 0
    bearish = 0

    reasons = []



    if isinstance(
        order_block,
        dict
    ):


        if order_block.get(
            "found",
            False
        ):


            if order_block.get(
                "type"
            ) == "BULLISH":


                bullish += 15

                reasons.append(
                    "BULLISH_ORDER_BLOCK"
                )



            elif order_block.get(
                "type"
            ) == "BEARISH":


                bearish += 15

                reasons.append(
                    "BEARISH_ORDER_BLOCK"
                )



    if isinstance(
        fvg,
        dict
    ):


        if fvg.get(
            "found",
            False
        ):


            if fvg.get(
                "type"
            ) == "BULLISH":


                bullish += 10

                reasons.append(
                    "BULLISH_FVG"
                )



            elif fvg.get(
                "type"
            ) == "BEARISH":


                bearish += 10

                reasons.append(
                    "BEARISH_FVG"
                )



    return (
        bullish,
        bearish,
        reasons
    )



# ============================================================
# CONFLUENCE BONUS
# ============================================================


def calculate_confluence_bonus(
        structure,
        sweep,
        order_block,
        fvg
):


    bullish = 0
    bearish = 0



    if not isinstance(
        structure,
        dict
    ):

        return (
            bullish,
            bearish
        )



    if not structure.get(
        "bos",
        False
    ):

        return (
            bullish,
            bearish
        )



    if not isinstance(
        sweep,
        dict
    ):

        return (
            bullish,
            bearish
        )



    if not sweep.get(
        "sweep",
        False
    ):

        return (
            bullish,
            bearish
        )



    sweep_type = sweep.get(
        "type"
    )


    ob_type = order_block.get(
        "type"
    )


    fvg_type = fvg.get(
        "type"
    )



    if (

        sweep_type == "SELL_SIDE_SWEEP"

        and ob_type == "BULLISH"

        and fvg_type == "BULLISH"

    ):

        bullish += 20



    if (

        sweep_type == "BUY_SIDE_SWEEP"

        and ob_type == "BEARISH"

        and fvg_type == "BEARISH"

    ):

        bearish += 20



    return (
        bullish,
        bearish
    )



# ============================================================
# QUALITY
# ============================================================


def calculate_quality(
        score
):


    if score >= 75:

        return "HIGH"



    elif score >= 50:

        return "MEDIUM"



    return "LOW"# ============================================================
# FINAL SMART MONEY QUALITY ANALYSIS
# ============================================================


def analyze_smart_money_quality(
        klines,
        structure,
        liquidity,
        sweep,
        order_blocks,
        fvg
):


    current_price = get_current_price(
        klines
    )



    order_block = select_best_order_block(
        order_blocks,
        current_price
    )



    fvg_zone = select_best_fvg(
        fvg,
        current_price
    )



    structure_bull, structure_bear, structure_reason = calculate_structure_score(
        structure
    )



    liquidity_bull, liquidity_bear, liquidity_reason = calculate_liquidity_score(
        sweep
    )



    zone_bull, zone_bear, zone_reason = calculate_zone_score(
        order_block,
        fvg_zone
    )



    bonus_bull, bonus_bear = calculate_confluence_bonus(
        structure,
        sweep,
        order_block,
        fvg_zone
    )



    bullish_score = (

        structure_bull +

        liquidity_bull +

        zone_bull +

        bonus_bull

    )



    bearish_score = (

        structure_bear +

        liquidity_bear +

        zone_bear +

        bonus_bear

    )



    # ========================================================
    # OPPOSITE ZONE PENALTY
    # ========================================================


    if order_block.get(
        "found",
        False
    ):


        if (

            bullish_score > bearish_score

            and order_block.get(
                "type"
            ) == "BEARISH"

        ):

            bullish_score -= 10



        elif (

            bearish_score > bullish_score

            and order_block.get(
                "type"
            ) == "BULLISH"

        ):

            bearish_score -= 10





    if fvg_zone.get(
        "found",
        False
    ):


        if (

            bullish_score > bearish_score

            and fvg_zone.get(
                "type"
            ) == "BEARISH"

        ):

            bullish_score -= 8



        elif (

            bearish_score > bullish_score

            and fvg_zone.get(
                "type"
            ) == "BULLISH"

        ):

            bearish_score -= 8



    bullish_score = max(
        bullish_score,
        0
    )


    bearish_score = max(
        bearish_score,
        0
    )



    conflict = False



    if (

        bullish_score > 0

        and bearish_score > 0

    ):


        if abs(
            bullish_score - bearish_score
        ) < 15:


            conflict = True



    if bullish_score > bearish_score:


        bias = "LONG"

        final_score = bullish_score



    elif bearish_score > bullish_score:


        bias = "SHORT"

        final_score = bearish_score



    else:


        bias = "NEUTRAL"

        final_score = 0



    if conflict:

        final_score *= 0.85



    final_score = min(
        max(final_score, 0),
        100
    )



    quality = calculate_quality(
        final_score
    )



    return {


        "smart_money_bias":

            bias,



        "smart_money_score":

            round(
                final_score,
                2
            ),



        "quality":

            quality,



        "bullish_score":

            bullish_score,



        "bearish_score":

            bearish_score,



        "conflict":

            conflict,



        "smart_money_reasons":

            (

                structure_reason +

                liquidity_reason +

                zone_reason

            ),



        "current_price":

            current_price,



        "order_block":

            order_block,



        "fvg":

            fvg_zone,



        "structure":

            structure,



        "liquidity":

            liquidity,



        "sweep":

            sweep

    }