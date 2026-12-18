# ============================================================
# MEMEHUNTER V9
# SIGNAL LEVEL ENGINE
#
# Compatible with V75 Pipeline
#
# Inputs:
# total_score
# market_score
# derivatives_score
# exhaustion_score
# confidence
#
# FIX: Removed WATCH and SETUP levels
# FIX: Only ELITE and STRONG are valid
# FIX: Signals below 75 return None (IGNORE)
# ============================================================


def get_signal_level(
        total_score,
        market_score=0,
        derivatives_score=0,
        exhaustion_score=0,
        confidence=0
):
    """
    Calculate signal level based on scores and confidence
    Returns only ELITE or STRONG - WATCH and SETUP are removed
    
    Returns:
        "ELITE": score >= 85
        "STRONG": score >= 75
        None: score < 75 (IGNORE - signal is completely discarded)
    """
    # Base Hunter Score
    final_score = total_score

    # Confidence adjustment
    if confidence >= 85:
        final_score += 15
    elif confidence >= 80:
        final_score += 10
    elif confidence >= 60:
        final_score += 5

    # ====================================================
    # FIX: Only ELITE and STRONG
    # WATCH and SETUP are completely removed
    # Signals below 75 return None (IGNORE)
    # ====================================================

    if final_score >= 85:
        return "ELITE"

    if final_score >= 75:
        return "STRONG"

    # ====================================================
    # All signals below 75 are ignored (return None)
    # ====================================================
    return None  # Changed from "IGNORE" to None