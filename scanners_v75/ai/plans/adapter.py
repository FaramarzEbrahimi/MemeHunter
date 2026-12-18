# ============================================================
# AI PLAN ADAPTER
# داده‌های سیگنال را برای PLAN DETECTOR آماده می‌کند
# ============================================================

from .detector import detect_plan


def build_plan_context(signal, decision, hunter, features):
    """
    تبدیل داده‌های سیگنال به فرمت مورد نیاز Plan Detector
    """
    market_structure = hunter.get("market_structure", {})
    market_details = market_structure.get("details", {})
    
    early_signal = decision.get("early_signal", {})
    smart_money = decision.get("smart_money", {})
    
    return {
        "symbol": signal.get("symbol", "UNKNOWN"),
        "direction": decision.get("direction", "NEUTRAL"),
        "timestamp": signal.get("time", ""),
        
        # Price Changes
        "change_24h": market_details.get("24h", 0),
        "change_15m": market_details.get("15m", 0),
        "change_3m": market_details.get("3m_trigger", 0),
        "change_1m": market_details.get("1m_trigger", 0),
        
        # OI
        "oi_change": features.get("oi_change", 0),
        "oi_relationship": features.get("oi_relationship", "NEUTRAL"),
        "oi_divergence": features.get("oi_divergence", False),
        
        # Flow
        "flow_imbalance": features.get("flow_imbalance", 0),
        "flow_pressure": features.get("flow_pressure", "NEUTRAL"),
        
        # Liquidation
        "liquidation_side": features.get("liquidation_side", "NONE"),
        "liquidation_score": features.get("liquidation_score", 0),
        
        # Volume
        "volume_ratio": features.get("volume_ratio", 0),
        "volume_spike": features.get("volume_spike", False),
        "volume_acceleration": features.get("volume_acceleration", 0),
        
        # Sweep
        "sweep_detected": features.get("sweep_detected", False),
        "sweep_type": features.get("sweep_type", "NONE"),
        "sweep_strength": features.get("sweep_strength", 0),
        
        # Wall
        "wall_detected": features.get("wall_detected", False),
        "wall_side": features.get("wall_side", "NONE"),
        "wall_removal": features.get("wall_removal", False),
        
        # Order Book
        "orderbook_imbalance": features.get("orderbook_imbalance", 0),
        
        # Funding
        "funding": features.get("funding", 0),
        
        # Smart Money
        "smart_money_conflict": smart_money.get("conflict", False),
        "smart_money_confirmed": smart_money.get("conflict") == False and smart_money.get("direction") != "NEUTRAL",
        
        # Early Reversal
        "early_reversal": early_signal.get("signal", False),
        "early_score": early_signal.get("early_score", 0)
    }


def analyze_plan(signal, decision, hunter, features):
    """
    تحلیل Plan برای یک سیگنال
    Returns: نتیجه تحلیل Plan
    """
    context = build_plan_context(signal, decision, hunter, features)
    return detect_plan(context)