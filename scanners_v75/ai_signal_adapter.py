"""
============================================================
MEMEHUNTER V9 AI SIGNAL ADAPTER
------------------------------------------------------------
Convert MemeHunter pipeline output into AI Reviewer format

IMPORTANT:
- AI does NOT change decisions
- AI does NOT modify Hunter Score
- AI only reviews final signal
============================================================
"""


def build_ai_signal(
        symbol,
        hunter,
        decision,
        smart_money
):
    """
    Build clean signal payload for AI Reviewer.
    """


    if not isinstance(hunter, dict):
        hunter = {}


    if not isinstance(decision, dict):
        decision = {}


    if not isinstance(smart_money, dict):
        smart_money = {}



    sm_direction = smart_money.get(
        "direction",
        "NEUTRAL"
    )


    sm_confidence = smart_money.get(
        "confidence",
        0
    )


    sm_reasons = smart_money.get(
        "reasons",
        []
    )



    smart_money_summary = {

        "direction": sm_direction,

        "confidence": sm_confidence,

        "reasons": sm_reasons

    }



    return {


        "symbol": symbol,


        "direction":
            decision.get(
                "direction",
                "WATCH"
            ),


        "hunter_score":
            hunter.get(
                "total_score",
                0
            ),


        "market_score":
            hunter.get(
                "market_score",
                hunter.get(
                    "market_structure",
                    {}
                ).get(
                    "score",
                    0
                )
            ),


        "derivatives_score":
            hunter.get(
                "derivatives_score",
                hunter.get(
                    "derivatives",
                    {}
                ).get(
                    "score",
                    0
                )
            ),


        "exhaustion_score":
            hunter.get(
                "exhaustion",
                {}
            ).get(
                "score",
                0
            ),


        "confidence":
            decision.get(
                "confidence",
                0
            ),


        "signal_level":
            decision.get(
                "signal_level",
                "NO_SIGNAL"
            ),


        "smart_money":
            smart_money_summary,


        "votes":
            decision.get(
                "votes",
                []
            ),


        "reason":
            "MemeHunter Decision Engine output review"

    }



# ============================================================
# COMPATIBILITY FOR MAIN_V75 AI LAYER
# ============================================================

def build_ai_signal_context(
        symbol,
        hunter,
        decision,
        smart_money
):
    """
    Compatibility wrapper.
    Used by main_v75.py AI Reviewer layer.

    AI remains reviewer only.
    No decision modification.
    """

    return build_ai_signal(
        symbol,
        hunter,
        decision,
        smart_money
    )