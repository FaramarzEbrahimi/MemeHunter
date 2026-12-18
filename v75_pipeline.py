# ============================================================
# MEMEHUNTER V9
# V75 PIPELINE + SMART MONEY + AI REVIEWER INTEGRATION
#
# FIX:
# - Prevent dict injection into smart_money_engine
# - Safe symbol handling
# - Stable Smart Money vote
# - AI Reviewer Layer Added
# - Fixed features passing to trade_formatter
#
# IMPORTANT:
# AI is ONLY reviewer.
# AI does NOT modify:
# - Hunter Score
# - Confidence
# - Decision Engine
#
# Flow:
#
# Market Structure
#        |
# Derivatives
#        |
# Smart Money
#        |
# Votes
#        |
# Decision Engine
#        |
# Signal Level
#        |
# AI Reviewer
#        |
# Trade Formatter
#
# ============================================================

from scanners_v75.market_structure_engine import (
    calculate_market_structure
)

from scanners_v75.derivatives_engine import (
    calculate_derivatives_score
)

from scanners_v75.hunter_score import (
    calculate_hunter_score
)

from scanners_v75.decision_engine import (
    calculate_direction
)

from scanners_v75.signal_level import (
    get_signal_level
)

from scanners_v75.trade_formatter import (
    format_trade_signal
)

from scanners_v75.smart_money_adapter import (
    get_smart_money_vote
)

# ============================================================
# AI REVIEWER IMPORT
# ============================================================

from scanners_v75.ai.ai_manager import (
    AIManager
)

from scanners_v75.ai_signal_adapter import (
    build_ai_signal
)

# ============================================================
# SMART MONEY SAFE WRAPPER
# ============================================================

def safe_smart_money_vote(symbol):
    try:
        if not isinstance(symbol, str):
            return {
                "module": "SMART_MONEY",
                "direction": "NEUTRAL",
                "confidence": 0,
                "strength": 0,
                "reasons": ["INVALID_SYMBOL"],
                "raw": {}
            }

        return get_smart_money_vote(symbol)

    except Exception as e:
        return {
            "module": "SMART_MONEY",
            "direction": "NEUTRAL",
            "confidence": 0,
            "strength": 0,
            "reasons": [str(e)],
            "raw": {"error": str(e)}
        }


# ============================================================
# MAIN PIPELINE
# ============================================================

def run_v75_pipeline(
    symbol,
    price,
    atr,
    change_24h,
    change_15m,
    change_5m,
    change_1m,
    oi_change,
    oi_momentum,
    volume_ratio,
    acceleration,
    funding
):
    # ========================================================
    # MARKET STRUCTURE
    # ========================================================

    market = calculate_market_structure(
        change_24h,
        change_15m,
        change_5m,
        change_1m
    )

    # ========================================================
    # DERIVATIVES
    # ========================================================

    derivatives = calculate_derivatives_score(
        oi_change,
        oi_momentum,
        volume_ratio,
        acceleration,
        funding
    )

    # ========================================================
    # SMART MONEY ENGINE
    # ========================================================

    smart_money_vote = safe_smart_money_vote(symbol)

    # ========================================================
    # HUNTER SCORE
    # ========================================================

    hunter = calculate_hunter_score(
        market,
        derivatives
    )

    # ========================================================
    # COLLECT VOTES
    # ========================================================

    votes = []

    if isinstance(market, dict):
        votes.extend(market.get("votes", []))

    if isinstance(derivatives, dict):
        votes.extend(derivatives.get("votes", []))

    votes.append(smart_money_vote)

    # ========================================================
    # DECISION ENGINE
    # ========================================================

    decision = calculate_direction(votes)

    if not isinstance(decision, dict):
        decision = {
            "direction": "NEUTRAL",
            "confidence": 0
        }

    # ========================================================
    # SIGNAL LEVEL
    # ========================================================

    level = get_signal_level(
        total_score=hunter.get("total_score", 0),
        market_score=hunter.get("market_score", 0),
        derivatives_score=hunter.get("derivatives_score", 0),
        exhaustion_score=hunter.get("exhaustion_score", 0),
        confidence=decision.get("confidence", 0)
    )

    decision["signal_level"] = level

    # ========================================================
    # SMART MONEY DEBUG
    # ========================================================

    smart_money_debug = {
        "direction": smart_money_vote.get("direction", "NEUTRAL"),
        "confidence": smart_money_vote.get("confidence", 0),
        "reasons": smart_money_vote.get("reasons", [])
    }

    # ========================================================
    # AI REVIEWER
    # ========================================================

    ai_review = None

    try:
        ai_manager = AIManager()

        ai_signal = build_ai_signal(
            symbol,
            hunter,
            decision,
            smart_money_debug
        )

        ai_review = ai_manager.review_signal(ai_signal)

    except Exception:
        ai_review = None

    # ========================================================
    # TRADE FORMATTER - FIXED: pass decision with features
    # ========================================================

    # Ensure decision contains price and atr for levels
    if "price" not in decision:
        decision["price"] = price

    if "atr" not in decision:
        decision["atr"] = atr

    trade = format_trade_signal(
        symbol,
        price,
        atr,
        decision,
        hunter
    )

    # ========================================================
    # FINAL OUTPUT
    # ========================================================

    return {
        "symbol": symbol,
        "hunter": hunter,
        "smart_money": smart_money_debug,
        "votes": votes,
        "decision": decision,
        "ai_review": ai_review.to_dict() if ai_review else None,
        "trade": trade
    }