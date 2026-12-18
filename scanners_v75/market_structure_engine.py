# ============================================================
# MEMEHUNTER V8.6
# MARKET STRUCTURE ENGINE
#
# Exhaustion + Reversal Direction Engine
#
# Context:
# 24H + 15M
#
# Trigger:
# 3M + 1M
# ============================================================


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))


# ============================================================
# SCORE FUNCTIONS
# ============================================================


def score_24h(change):
    change = abs(float(change))
    if change >= 25:
        return 20
    if change >= 15:
        return 15
    if change >= 8:
        return 10
    if change >= 5:
        return 5
    return 0


def score_15m(change):
    change = abs(float(change))
    if change >= 2:
        return 10
    if change >= 1:
        return 7
    if change >= 0.5:
        return 4
    return 0


def score_reversal(change):
    change = abs(float(change))
    if change >= 2:
        return 20
    if change >= 1:
        return 15
    if change >= 0.5:
        return 10
    if change >= 0.2:
        return 5
    return 0


# ============================================================
# DIRECTION
# ============================================================


def get_direction(change):
    change = float(change)
    if change > 0:
        return "LONG"
    elif change < 0:
        return "SHORT"
    return "NEUTRAL"


# ============================================================
# VOTE CREATOR
# ============================================================


def create_vote(module, change, weight):
    direction = get_direction(change)
    strength = min(abs(float(change)) * 2, 10)
    return {
        "module": module,
        "direction": direction,
        "strength": round(strength, 2),
        "weight": weight
    }


# ============================================================
# REVERSAL DETECTOR - 3M
# ============================================================


def detect_reversal(change_24h, change_15m, change_3m, change_1m):
    d24 = get_direction(change_24h)
    d15 = get_direction(change_15m)
    d3 = get_direction(change_3m)
    d1 = get_direction(change_1m)

    if (d24 == "LONG" and d15 == "LONG" and d3 == "SHORT" and d1 == "SHORT"):
        return {
            "direction": "SHORT",
            "setup": "PUMP_EXHAUSTION_REVERSAL",
            "reason": ["24H Pump", "15M Extended", "3M Breakdown", "1M Trigger"]
        }

    if (d24 == "SHORT" and d15 == "SHORT" and d3 == "LONG" and d1 == "LONG"):
        return {
            "direction": "LONG",
            "setup": "DUMP_EXHAUSTION_REVERSAL",
            "reason": ["24H Dump", "15M Extended", "3M Recovery", "1M Trigger"]
        }

    return {
        "direction": "NEUTRAL",
        "setup": "NO_REVERSAL",
        "reason": []
    }


# ============================================================
# PENALTY
# ============================================================


def calculate_penalty(reversal):
    if reversal["direction"] != "NEUTRAL":
        return 0
    return 5


# ============================================================
# MAIN ENGINE - 3M
# ============================================================


def calculate_market_structure(change_24h, change_15m, change_3m, change_1m):
    s24 = score_24h(change_24h)
    s15 = score_15m(change_15m)
    s3 = score_reversal(change_3m)
    s1 = score_reversal(change_1m)

    reversal = detect_reversal(change_24h, change_15m, change_3m, change_1m)

    bonus = 20 if reversal["direction"] != "NEUTRAL" else 0
    penalty = calculate_penalty(reversal)

    total = s24 + s15 + s3 + s1 + bonus - penalty
    total = clamp(total, 0, 70)

    votes = [
        create_vote("24H", change_24h, 10),
        create_vote("15M", change_15m, 15),
        create_vote("3M", change_3m, 20),
        create_vote("1M", change_1m, 10)
    ]

    return {
        "score": round(total, 2),
        "max": 70,
        "direction": reversal["direction"],
        "setup": reversal["setup"],
        "reason": reversal["reason"],
        "penalty": penalty,
        "reversal_bonus": bonus,
        "details": {
            "24h": s24,
            "15m": s15,
            "3m_trigger": s3,
            "1m_trigger": s1
        },
        "votes": votes
    }


# ============================================================
# END
# ============================================================