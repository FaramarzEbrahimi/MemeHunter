# ============================================================
# MEMEHUNTER V9
# SMART MONEY ADAPTER V5
#
# FINAL SAFE INTEGRATION
#
# Engine
#    |
# Filter
#    |
# Adapter Vote
#
# RULES:
# - No Hunter Score change
# - No strategy change
# - Smart Money = confirmation layer
# ============================================================


from scanners_v75.smart_money_engine import (
    analyze_smart_money
)


from scanners_v75.smart_money_filter import (
    analyze_smart_money_filter
)



def safe_dict(value):

    if isinstance(value, dict):
        return value

    return {}



def safe_float(value, default=0):

    try:
        return float(value)

    except:

        return default



# ============================================================
# SMART MONEY VOTE BUILDER
# ============================================================


def get_smart_money_vote(symbol):

    try:


        raw = analyze_smart_money(

            symbol=symbol,

            interval="5m",

            limit=100

        )


        raw = safe_dict(raw)



        if not raw:


            return {

                "module": "SMART_MONEY",
                "direction": "NEUTRAL",
                "confidence": 0,
                "strength": 0,
                "weight": 3.0,
                "quality": "LOW",
                "conflict": False,
                "reasons": [
                    "EMPTY_RESPONSE"
                ],
                "raw": {}

            }




        if "error" in raw:


            return {

                "module": "SMART_MONEY",
                "direction": "NEUTRAL",
                "confidence": 0,
                "strength": 0,
                "weight": 3.0,
                "quality": "LOW",
                "conflict": True,
                "reasons": [
                    raw.get(
                        "error"
                    )
                ],
                "raw": raw

            }




        structure = safe_dict(
            raw.get("structure")
        )


        sweep = safe_dict(
            raw.get("sweep")
        )


        order_block = safe_dict(
            raw.get("order_block")
        )


        fvg = safe_dict(
            raw.get("fvg")
        )




        filtered = analyze_smart_money_filter(

            structure,

            sweep,

            order_block,

            fvg

        )


        filtered = safe_dict(filtered)




        direction = filtered.get(

            "direction",

            raw.get(
                "bias",
                "NEUTRAL"
            )

        )



        engine_confidence = safe_float(

            raw.get(

                "confidence",

                raw.get(
                    "smart_money_score",
                    0
                )

            )

        )



        filter_score = safe_float(

            filtered.get(

                "smart_money_score",

                0

            )

        )




        confidence = round(

            (

                engine_confidence * 0.7

                +

                filter_score * 0.3

            ),

            2

        )




        strength = round(

            confidence / 10,

            2

        )





        reasons = filtered.get(

            "signals",

            raw.get(

                "smart_money_reasons",

                []

            )

        )



        if not isinstance(

            reasons,

            list

        ):

            reasons = [

                str(reasons)

            ]





        return {


            "module":

                "SMART_MONEY",



            "direction":

                direction,



            "confidence":

                confidence,



            "strength":

                strength,



            "weight":

                3.0,



            "quality":

                filtered.get(

                    "quality",

                    "LOW"

                ),



            "conflict":

                filtered.get(

                    "conflict",

                    False

                ),



            "reasons":

                reasons,



            "raw":

                raw,



            "filter":

                filtered

        }




    except Exception as e:


        return {


            "module":

                "SMART_MONEY",



            "direction":

                "NEUTRAL",



            "confidence":

                0,



            "strength":

                0,



            "weight":

                3.0,



            "quality":

                "LOW",



            "conflict":

                True,



            "reasons":

                [

                    str(e)

                ],



            "raw":

                {

                    "error":

                        str(e)

                }

        }




# ============================================================
# COMPATIBILITY WRAPPER
# ============================================================


def smart_money_to_vote(symbol):

    return get_smart_money_vote(symbol)