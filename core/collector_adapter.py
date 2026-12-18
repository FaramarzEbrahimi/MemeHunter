"""
Module: core/collector_adapter.py
Purpose: Collect and store signal data for analysis
Phase 2 - Passive Collection
Phase 4 - Statistical Validation

FIXED: TypeError: argument of type 'float' is not iterable
"""

import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


# ============================================================
# CONFIGURATION
# ============================================================

COLLECTOR_DIR = Path("data/collector")
COLLECTOR_DIR.mkdir(parents=True, exist_ok=True)

FEATURES_LOG = COLLECTOR_DIR / "features_log.csv"
SIGNALS_LOG = COLLECTOR_DIR / "signals_log.json"


# ============================================================
# SAFE EXTRACT FUNCTIONS (FIXED)
# ============================================================

def safe_get(data: Any, key: str, default=0) -> Any:
    """
    Safely get value from dict or return default
    FIXED: Handles non-dict types
    """
    if isinstance(data, dict):
        return data.get(key, default)
    return default


def safe_get_float(data: Any, key: str, default=0.0) -> float:
    """
    Safely get float value from dict or return default
    """
    try:
        value = safe_get(data, key, default)
        return float(value) if value is not None else default
    except (ValueError, TypeError):
        return default


def safe_get_bool(data: Any, key: str, default=False) -> bool:
    """
    Safely get bool value from dict or return default
    """
    try:
        value = safe_get(data, key, default)
        return bool(value) if value is not None else default
    except (ValueError, TypeError):
        return default


# ============================================================
# EXTRACT VOLUME DATA (FIXED)
# ============================================================

def extract_volume_data(signal: Dict[str, Any]) -> tuple:
    """
    Extract volume data from signal
    FIXED: Added type checking for hunter
    
    Returns:
        (volume_ratio, acceleration, volumes)
    """
    volume_ratio = 0.0
    acceleration = 0.0
    volumes = []
    
    try:
        # ====================================================
        # FIX: Check if signal is dict before accessing
        # ====================================================
        
        if not isinstance(signal, dict):
            logger.warning(f"Signal is not a dict: {type(signal)}")
            return volume_ratio, acceleration, volumes
        
        # ====================================================
        # Extract features (Phase 2)
        # ====================================================
        
        features = signal.get("features", {})
        if isinstance(features, dict):
            volume_ratio = safe_get_float(features, "volume_ratio", 0)
            volumes = features.get("volumes", [])
            
            # If volumes not in features, create from volume_ratio
            if not volumes and volume_ratio > 0:
                volumes = [volume_ratio] * 10  # Sample data
        
        # ====================================================
        # Extract hunter score safely (FIXED)
        # ====================================================
        
        hunter = signal.get("hunter_score")
        
        # ====================================================
        # FIX: Check if hunter is dict before using 'in'
        # ====================================================
        
        if isinstance(hunter, dict):
            # Hunter is a dict - extract data
            if "volume" in hunter:
                acceleration = safe_get_float(hunter, "volume", 0)
            
            # Try hunter_score dict structure
            if "breakdown" in hunter:
                breakdown = hunter.get("breakdown", {})
                if isinstance(breakdown, dict):
                    if "volume" in breakdown:
                        acceleration = safe_get_float(breakdown, "volume", 0)
        elif isinstance(hunter, (int, float)):
            # Hunter is a number - use as is
            # No acceleration data available
            pass
        else:
            # Hunter is None or other type
            pass
        
        # ====================================================
        # Also check volume acceleration from features
        # ====================================================
        
        if isinstance(features, dict):
            features_accel = safe_get_float(features, "volume_acceleration", 0)
            if features_accel != 0:
                acceleration = features_accel
        
        # ====================================================
        # Extract from volume_acceleration key
        # ====================================================
        
        vol_accel = signal.get("volume_acceleration", {})
        if isinstance(vol_accel, dict):
            accel_score = safe_get_float(vol_accel, "score", 0)
            if accel_score != 0:
                acceleration = accel_score
        
    except Exception as e:
        logger.error(f"Error extracting volume data: {e}")
    
    return volume_ratio, acceleration, volumes


# ============================================================
# EXTRACT OI DATA (FIXED)
# ============================================================

def extract_oi_data(signal: Dict[str, Any]) -> tuple:
    """
    Extract OI data from signal
    
    Returns:
        (oi_value, oi_relationship, oi_strength)
    """
    oi_value = 0.0
    oi_relationship = "NEUTRAL"
    oi_strength = 0.0
    
    try:
        if not isinstance(signal, dict):
            return oi_value, oi_relationship, oi_strength
        
        features = signal.get("features", {})
        if isinstance(features, dict):
            oi_value = safe_get_float(features, "oi_value", 0)
            oi_relationship = safe_get(features, "oi_relationship", "NEUTRAL")
            oi_strength = safe_get_float(features, "oi_strength", 0)
        
        # Also check oi_price_relationship
        oi_price = signal.get("oi_price_relationship", {})
        if isinstance(oi_price, dict):
            if oi_value == 0:
                oi_value = safe_get_float(oi_price, "score", 0)
            if oi_relationship == "NEUTRAL":
                oi_relationship = safe_get(oi_price, "relationship", "NEUTRAL")
            if oi_strength == 0:
                oi_strength = safe_get_float(oi_price, "strength", 0)
        
    except Exception as e:
        logger.error(f"Error extracting OI data: {e}")
    
    return oi_value, oi_relationship, oi_strength


# ============================================================
# EXTRACT SWEEP DATA
# ============================================================

def extract_sweep_data(signal: Dict[str, Any]) -> tuple:
    """
    Extract sweep data from signal
    
    Returns:
        (sweep_detected, sweep_type, sweep_price)
    """
    sweep_detected = False
    sweep_type = None
    sweep_price = None
    
    try:
        if not isinstance(signal, dict):
            return sweep_detected, sweep_type, sweep_price
        
        features = signal.get("features", {})
        if isinstance(features, dict):
            sweep_detected = safe_get_bool(features, "sweep_detected", False)
            sweep_type = safe_get(features, "sweep_type", None)
            sweep_price = safe_get(features, "sweep_price", None)
        
        # Also check sweep_data
        sweep_data = signal.get("sweep_data", {})
        if isinstance(sweep_data, dict):
            if not sweep_detected:
                sweep_detected = safe_get_bool(sweep_data, "sweep_detected", False)
            if not sweep_type:
                sweep_type = safe_get(sweep_data, "sweep_type", None)
            if not sweep_price:
                sweep_price = safe_get(sweep_data, "sweep_price", None)
        
    except Exception as e:
        logger.error(f"Error extracting sweep data: {e}")
    
    return sweep_detected, sweep_type, sweep_price


# ============================================================
# EXTRACT DERIVATIVES DATA
# ============================================================

def extract_derivatives_data(signal: Dict[str, Any]) -> tuple:
    """
    Extract derivatives data from signal
    
    Returns:
        (oi_change, funding, oi_momentum)
    """
    oi_change = 0.0
    funding = 0.0
    oi_momentum = 0.0
    
    try:
        if not isinstance(signal, dict):
            return oi_change, funding, oi_momentum
        
        data = signal.get("data", {})
        if isinstance(data, dict):
            oi_change = safe_get_float(data, "oi_change", 0)
            funding = safe_get_float(data, "funding", 0)
            oi_momentum = safe_get_float(data, "oi_momentum", 0)
        
    except Exception as e:
        logger.error(f"Error extracting derivatives data: {e}")
    
    return oi_change, funding, oi_momentum


# ============================================================
# EXTRACT DECISION DATA
# ============================================================

def extract_decision_data(signal: Dict[str, Any]) -> tuple:
    """
    Extract decision data from signal
    
    Returns:
        (direction, confidence, level, score)
    """
    direction = "WATCH"
    confidence = 0.0
    level = "IGNORE"
    score = 0.0
    
    try:
        if not isinstance(signal, dict):
            return direction, confidence, level, score
        
        # Decision
        decision = signal.get("decision", {})
        if isinstance(decision, dict):
            direction = safe_get(decision, "direction", "WATCH")
            confidence = safe_get_float(decision, "confidence", 0)
            level = safe_get(decision, "signal_level", "IGNORE")
        
        # Score from signal
        score = safe_get_float(signal, "hunter_score", 0)
        
        # If score is 0, try from decision
        if score == 0 and isinstance(decision, dict):
            score = safe_get_float(decision, "hunter_score", 0)
        
    except Exception as e:
        logger.error(f"Error extracting decision data: {e}")
    
    return direction, confidence, level, score


# ============================================================
# MAIN COLLECTOR FUNCTION (FIXED)
# ============================================================

def collect_from_signal(signal: Dict[str, Any]) -> bool:
    """
    Collect and store signal data
    FIXED: Added proper type checking
    
    Args:
        signal: Signal dictionary
        
    Returns:
        True if collected successfully
    """
    try:
        # ====================================================
        # FIX: Check if signal is dict
        # ====================================================
        
        if not isinstance(signal, dict):
            logger.error(f"Signal is not a dict: {type(signal)}")
            return False
        
        # ====================================================
        # Extract all data with safe functions
        # ====================================================
        
        symbol = safe_get(signal, "symbol", "UNKNOWN")
        timestamp = safe_get(signal, "timestamp", datetime.now().isoformat())
        
        # Volume data
        volume_ratio, acceleration, volumes = extract_volume_data(signal)
        
        # OI data
        oi_value, oi_relationship, oi_strength = extract_oi_data(signal)
        
        # Sweep data
        sweep_detected, sweep_type, sweep_price = extract_sweep_data(signal)
        
        # Derivatives data
        oi_change, funding, oi_momentum = extract_derivatives_data(signal)
        
        # Decision data
        direction, confidence, level, score = extract_decision_data(signal)
        
        # Reasons
        reasons = signal.get("reasons", [])
        if not isinstance(reasons, list):
            reasons = []
        
        # AI Review
        ai_review = signal.get("ai_review", {})
        ai_approved = False
        ai_confidence = 0.0
        if isinstance(ai_review, dict):
            ai_approved = safe_get_bool(ai_review, "approved", False)
            ai_confidence = safe_get_float(ai_review, "confidence", 0)
        
        # ====================================================
        # Build collector record
        # ====================================================
        
        record = {
            "timestamp": timestamp,
            "symbol": symbol,
            "direction": direction,
            "level": level,
            "score": score,
            "confidence": confidence,
            "volume_ratio": volume_ratio,
            "volume_acceleration": acceleration,
            "oi_value": oi_value,
            "oi_relationship": oi_relationship,
            "oi_strength": oi_strength,
            "oi_change": oi_change,
            "funding": funding,
            "oi_momentum": oi_momentum,
            "sweep_detected": sweep_detected,
            "sweep_type": sweep_type,
            "sweep_price": sweep_price,
            "ai_approved": ai_approved,
            "ai_confidence": ai_confidence,
            "reasons": reasons[:5] if reasons else [],
            "collected_at": datetime.now().isoformat()
        }
        
        # ====================================================
        # Save to JSON log
        # ====================================================
        
        save_collector_record(record)
        
        # ====================================================
        # Save to CSV (append)
        # ====================================================
        
        save_collector_csv(record)
        
        logger.debug(f"✅ Collected signal for {symbol}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Collector error: {e}")
        return False


# ============================================================
# SAVE FUNCTIONS
# ============================================================

def save_collector_record(record: Dict[str, Any]) -> None:
    """
    Save record to JSON log
    """
    try:
        # Load existing records
        records = []
        if SIGNALS_LOG.exists():
            try:
                with open(SIGNALS_LOG, "r") as f:
                    records = json.load(f)
            except:
                records = []
        
        # Append new record
        records.append(record)
        
        # Keep last 1000 records
        if len(records) > 1000:
            records = records[-1000:]
        
        # Save
        with open(SIGNALS_LOG, "w") as f:
            json.dump(records, f, indent=2, default=str)
            
    except Exception as e:
        logger.error(f"Error saving collector record: {e}")


def save_collector_csv(record: Dict[str, Any]) -> None:
    """
    Save record to CSV
    """
    try:
        import csv
        
        # Define headers
        headers = [
            "timestamp", "symbol", "direction", "level", "score", "confidence",
            "volume_ratio", "volume_acceleration", "oi_value", "oi_relationship",
            "oi_strength", "oi_change", "funding", "oi_momentum",
            "sweep_detected", "sweep_type", "ai_approved", "ai_confidence"
        ]
        
        # Check if file exists
        file_exists = FEATURES_LOG.exists()
        
        # Write
        with open(FEATURES_LOG, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            
            if not file_exists:
                writer.writeheader()
            
            # Create row
            row = {h: record.get(h, "") for h in headers}
            writer.writerow(row)
            
    except Exception as e:
        logger.error(f"Error saving collector CSV: {e}")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_collected_signals(limit: int = 100) -> List[Dict]:
    """
    Get collected signals from JSON log
    
    Args:
        limit: Maximum number of signals to return
        
    Returns:
        List of signal records
    """
    try:
        if not SIGNALS_LOG.exists():
            return []
        
        with open(SIGNALS_LOG, "r") as f:
            records = json.load(f)
        
        return records[-limit:] if records else []
        
    except Exception as e:
        logger.error(f"Error getting collected signals: {e}")
        return []


def clear_collected_data() -> None:
    """
    Clear all collected data
    """
    try:
        if SIGNALS_LOG.exists():
            SIGNALS_LOG.unlink()
        if FEATURES_LOG.exists():
            FEATURES_LOG.unlink()
        logger.info("✅ Collected data cleared")
    except Exception as e:
        logger.error(f"Error clearing collected data: {e}")


# ============================================================
# TEST FUNCTION
# ============================================================

def test_collector():
    """
    Test collector with sample signal
    """
    test_signal = {
        "symbol": "CYSUSDT",
        "direction": "LONG",
        "level": "ELITE",
        "hunter_score": 87.77,
        "confidence": 86.26,
        "timestamp": datetime.now().isoformat(),
        "features": {
            "volume_ratio": 2.51,
            "volume_acceleration": 0.35,
            "oi_relationship": "STRONG",
            "oi_value": 1250000,
            "oi_strength": 80,
            "sweep_detected": False,
            "sweep_type": None
        },
        "reasons": ["24H Dump", "Strong OI/Volume Relationship", "BULLISH_STRUCTURE"],
        "ai_review": {
            "approved": True,
            "confidence": 90
        }
    }
    
    result = collect_from_signal(test_signal)
    print(f"Test result: {result}")
    
    # Show collected data
    records = get_collected_signals(5)
    print(f"Total records: {len(records)}")
    
    if records:
        print(f"Latest record: {records[-1]}")


# ============================================================
# END
# ============================================================

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_collector()