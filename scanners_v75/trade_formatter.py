# ============================================================
# MEMEHUNTER V9
# TRADE FORMATTER - PHASE 5 INTEGRATION
#
# Formats final trade signal with ALL features
# including volume_ratio and oi_relationship
# FIXED: Now properly receives features from decision
# FIXED: Removed all debug print statements
# FIXED: Added MFE and MAE extraction from hunter
# FIXED: MFE and MAE are ONLY for backtest/Excel (not Telegram)
# ============================================================

import logging
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


def format_trade_signal(
    symbol: str,
    price: float,
    atr: float,
    decision: Dict[str, Any],
    hunter: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Format final trade signal with all features

    Args:
        symbol: Trading symbol
        price: Current price
        atr: Average True Range
        decision: Decision from build_decision
        hunter: Hunter score results

    Returns:
        Formatted trade signal
    """

    try:
        price = float(price)
    except:
        price = 0

    try:
        atr = float(atr)
    except:
        atr = 0

    direction = decision.get("direction", "WATCH")
    confidence = decision.get("confidence", 0)
    signal_level = decision.get("signal_level", "IGNORE")
    hunter_score = decision.get("hunter_score", 0)
    setup = decision.get("setup", "NO_REVERSAL")
    reasons = decision.get("reason", [])
    
    # ========================================================
    # EXTRACT FEATURES FROM DECISION
    # ========================================================
    
    features = decision.get("features", {})
    volume_acceleration = decision.get("volume_acceleration", {})
    oi_price_relationship = decision.get("oi_price_relationship", {})

    # ========================================================
    # EXTRACT MFE AND MAE FROM HUNTER (ONLY FOR BACKTEST/EXCEL)
    # ========================================================
    mfe = 0
    mae = 0
    
    if isinstance(hunter, dict):
        # Try to get from hunter directly
        mfe = hunter.get("mfe", 0)
        mae = hunter.get("mae", 0)
        
        # If not found, try from breakdown
        if mfe == 0 and mae == 0:
            breakdown = hunter.get("breakdown", {})
            if isinstance(breakdown, dict):
                mfe = breakdown.get("mfe", 0)
                mae = breakdown.get("mae", 0)
        
        # If still not found, try from market_structure
        if mfe == 0 and mae == 0:
            market_structure = hunter.get("market_structure", {})
            if isinstance(market_structure, dict):
                mfe = market_structure.get("mfe", 0)
                mae = market_structure.get("mae", 0)

    # ========================================================
    # CALCULATE ENTRY ZONES
    # ========================================================

    entry_zone = None
    stop_loss = None
    tp1 = None
    tp2 = None

    # Check if decision already has levels
    if decision.get("entry_zone") and signal_level in ["ELITE", "STRONG"]:
        entry_zone = decision.get("entry_zone")
        stop_loss = decision.get("stop_loss")
        tp1 = decision.get("take_profit_1") or decision.get("tp1")
        tp2 = decision.get("take_profit_2") or decision.get("tp2")
    elif signal_level in ["ELITE", "STRONG"]:
        if direction == "LONG":
            entry_low = round(price * 0.998, 8)
            entry_high = round(price * 1.002, 8)
            stop_loss = round(price * 0.99, 8)
            tp1 = round(price * 1.02, 8)
            tp2 = round(price * 1.04, 8)
        elif direction == "SHORT":
            entry_low = round(price * 0.998, 8)
            entry_high = round(price * 1.002, 8)
            stop_loss = round(price * 1.01, 8)
            tp1 = round(price * 0.98, 8)
            tp2 = round(price * 0.96, 8)
        else:
            entry_low = None
            entry_high = None

        if entry_low is not None and entry_high is not None:
            entry_zone = {
                "low": entry_low,
                "high": entry_high
            }

    # ========================================================
    # BUILD FINAL SIGNAL
    # ========================================================

    signal = {
        "symbol": symbol,
        "direction": direction,
        "confidence": confidence,
        "signal_level": signal_level,
        "hunter_score": hunter_score,
        "setup": setup,
        "reasons": reasons,
        "entry_zone": entry_zone,
        "stop_loss": stop_loss,
        "tp1": tp1,
        "tp2": tp2,
        "price": price,
        "atr": atr,
        # ====================================================
        # FIX: MFE and MAE are kept for backtest/Excel only
        # They are NOT used in Telegram messages
        # ====================================================
        "mfe": mfe,
        "mae": mae,
        "timestamp": datetime.now().isoformat(),
        "smart_money": decision.get("smart_money", {}),
        "features": features,
        "volume_acceleration": volume_acceleration,
        "oi_price_relationship": oi_price_relationship
    }

    return signal


# ============================================================
# FORMAT FOR DISPLAY (Console)
# ============================================================

def format_signal_for_display(signal: Dict[str, Any]) -> str:
    """
    Format signal for console display
    """
    symbol = signal.get("symbol", "UNKNOWN")
    direction = signal.get("direction", "WATCH")
    level = signal.get("signal_level", "IGNORE")
    score = signal.get("hunter_score", 0)
    confidence = signal.get("confidence", 0)
    reasons = signal.get("reasons", [])

    dir_emoji = {
        "LONG": "🟢",
        "SHORT": "🔴",
        "WATCH": "🟡"
    }.get(direction, "⚪")

    level_emoji = {
        "ELITE": "🔥",
        "STRONG": "⭐",
        "WATCH": "💧",
        "IGNORE": "💤"
    }.get(level, "💤")

    lines = []
    lines.append("=" * 60)
    lines.append(f"{dir_emoji} {symbol} | {direction} | {level_emoji} {level} | SCORE: {score}")
    lines.append(f"   Confidence: {confidence}%")

    features = signal.get("features", {})
    if features:
        vol_ratio = features.get("volume_ratio", 0)
        oi_rel = features.get("oi_relationship", "N/A")
        if vol_ratio > 0:
            lines.append(f"   Volume Ratio: {vol_ratio}x")
        if oi_rel != "NEUTRAL":
            lines.append(f"   OI Relationship: {oi_rel}")

    # ========================================================
    # MFE/MAE shown in console display (for debugging)
    # ========================================================
    mfe = signal.get("mfe", 0)
    mae = signal.get("mae", 0)
    if mfe != 0 or mae != 0:
        lines.append(f"   MFE: {mfe}% | MAE: {mae}%")

    if reasons:
        lines.append("   Reasons:")
        for r in reasons[:5]:
            lines.append(f"     • {r}")

    entry_zone = signal.get("entry_zone")
    if entry_zone:
        lines.append(f"   Entry: {entry_zone.get('low')} - {entry_zone.get('high')}")
        lines.append(f"   Stop: {signal.get('stop_loss')}")
        lines.append(f"   TP1: {signal.get('tp1')}")
        lines.append(f"   TP2: {signal.get('tp2')}")

    lines.append("=" * 60)

    return "\n".join(lines)


# ============================================================
# FORMAT FOR EXCEL
# ============================================================

def format_signal_for_excel(signal: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format signal for Excel export
    Includes MFE and MAE for backtest analysis
    """
    features = signal.get("features", {})

    return {
        "Symbol": signal.get("symbol", ""),
        "Direction": signal.get("direction", ""),
        "Level": signal.get("signal_level", ""),
        "Score": signal.get("hunter_score", 0),
        "Confidence": signal.get("confidence", 0),
        "Setup": signal.get("setup", ""),
        "Entry_Low": signal.get("entry_zone", {}).get("low") if signal.get("entry_zone") else None,
        "Entry_High": signal.get("entry_zone", {}).get("high") if signal.get("entry_zone") else None,
        "Stop_Loss": signal.get("stop_loss"),
        "TP1": signal.get("tp1"),
        "TP2": signal.get("tp2"),
        "Price": signal.get("price", 0),
        "ATR": signal.get("atr", 0),
        # ====================================================
        # MFE and MAE are included in Excel for backtest
        # ====================================================
        "MFE": signal.get("mfe", 0),
        "MAE": signal.get("mae", 0),
        "Volume_Ratio": features.get("volume_ratio", 0),
        "OI_Relationship": features.get("oi_relationship", "NEUTRAL"),
        "Reasons": ", ".join(signal.get("reasons", [])[:5]),
        "Timestamp": signal.get("timestamp", "")
    }


# ============================================================
# FORMAT FOR TELEGRAM (WITHOUT MFE/MAE)
# ============================================================

def format_signal_for_telegram(signal: Dict[str, Any]) -> str:
    """
    Format signal for Telegram message
    FIX: MFE and MAe are EXCLUDED from Telegram
    """
    symbol = signal.get("symbol", "UNKNOWN")
    direction = signal.get("direction", "WATCH")
    level = signal.get("signal_level", "IGNORE")
    score = signal.get("hunter_score", 0)
    confidence = signal.get("confidence", 0)
    reasons = signal.get("reasons", [])

    dir_emoji = {
        "LONG": "🟢",
        "SHORT": "🔴",
        "WATCH": "🟡"
    }.get(direction, "⚪")

    level_emoji = {
        "ELITE": "💎",
        "STRONG": "🔥",
        "WATCH": "💤",
        "IGNORE": "💤"
    }.get(level, "💤")

    reason_text = "\n".join([f"✔ {r}" for r in reasons[:10]]) if reasons else "No specific reasons"

    entry_zone = signal.get("entry_zone")
    if entry_zone and isinstance(entry_zone, dict):
        entry_text = f"{entry_zone.get('low')} - {entry_zone.get('high')}"
    else:
        entry_text = "N/A"

    # ========================================================
    # MFE/MAE ARE NOT INCLUDED IN TELEGRAM MESSAGE
    # ========================================================

    message = f"""
{dir_emoji} <b>MEMEHUNTER SIGNAL</b> {dir_emoji}

<b>Symbol:</b> {symbol}

<b>SIDE:</b> {direction} {dir_emoji}

<b>Score:</b> {score}

<b>Confidence:</b> {confidence}%

<b>Level:</b> {level_emoji} {level}

<b>Entry:</b>
{entry_text}

<b>Stop Loss:</b>
{signal.get('stop_loss', 'N/A')}

<b>TP1:</b>
{signal.get('tp1', 'N/A')}

<b>TP2:</b>
{signal.get('tp2', 'N/A')}

<b>Reasons:</b>
{reason_text}

⏰ {signal.get('timestamp', datetime.now().isoformat())[:19]}
"""

    return message


# ============================================================
# END
# ============================================================