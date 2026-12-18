# ============================================================
# MEMEHUNTER V9
# FEATURE COLLECTOR V1.1
#
# PHASE 2 — PASSIVE COLLECTION
#
# Only collects data. No signal impact.
# No strategy change.
# No score change.
#
# UPDATED: Added order book features
# ============================================================

import os
import sys
import json
import csv
from datetime import datetime
from typing import Dict, List, Optional


# ============================================================
# PROJECT ROOT
# ============================================================

def get_project_root():

    if getattr(sys, "frozen", False):

        return os.path.dirname(
            sys.executable
        )

    return os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )


PROJECT_ROOT = get_project_root()
os.chdir(PROJECT_ROOT)


# ============================================================
# PATHS
# ============================================================

DATA_DIR = os.path.join(
    PROJECT_ROOT,
    "data"
)

COLLECTOR_DIR = os.path.join(
    DATA_DIR,
    "collector"
)

FEATURES_FILE = os.path.join(
    COLLECTOR_DIR,
    "features_log.csv"
)


# ============================================================
# INITIALIZE
# ============================================================

def ensure_collector_dir():

    if not os.path.exists(COLLECTOR_DIR):

        os.makedirs(
            COLLECTOR_DIR
        )


# ============================================================
# FEATURE 1: VOLUME ACCELERATION
# ============================================================

def calculate_volume_acceleration(
    volumes: List[float],
    current_volume: float
) -> Dict:
    """
    Calculate volume acceleration from recent volumes.

    Returns:
        {
            "volume_ratio": float,
            "acceleration": float,
            "is_spike": bool,
            "strength": float
        }
    """

    result = {
        "volume_ratio": 0.0,
        "acceleration": 0.0,
        "is_spike": False,
        "strength": 0.0
    }

    if not volumes or current_volume <= 0:
        return result

    avg_volume = sum(volumes[-10:]) / len(volumes[-10:]) if len(volumes) >= 10 else sum(volumes) / len(volumes)

    if avg_volume > 0:
        result["volume_ratio"] = round(
            current_volume / avg_volume,
            2
        )

    if result["volume_ratio"] >= 2.0:
        result["is_spike"] = True

    if len(volumes) >= 6:
        recent_avg = sum(volumes[-5:]) / 5
        older_avg = sum(volumes[-10:-5]) / 5

        if older_avg > 0:
            result["acceleration"] = round(
                ((recent_avg - older_avg) / older_avg) * 100,
                2
            )

    strength = 0
    if result["is_spike"]:
        strength += min(50, result["volume_ratio"] * 10)
    if result["acceleration"] > 10:
        strength += min(50, result["acceleration"])

    result["strength"] = min(100, strength)

    return result


# ============================================================
# FEATURE 2: OI / PRICE RELATIONSHIP
# ============================================================

def calculate_oi_price_relationship(
    oi: float,
    oi_change: float,
    price_change: float
) -> Dict:
    """
    Analyze OI and Price relationship.

    Returns:
        {
            "relationship": str,
            "interpretation": str,
            "strength": float
        }
    """

    result = {
        "relationship": "NEUTRAL",
        "interpretation": "No clear relationship",
        "strength": 0.0
    }

    if oi_change == 0 or price_change == 0:
        return result

    if price_change > 0 and oi_change > 0:
        result["relationship"] = "BULLISH_ALIGNED"
        result["interpretation"] = "Price up + OI up = New positions entering"
        result["strength"] = min(100, abs(oi_change) * 5)

    elif price_change > 0 and oi_change < 0:
        result["relationship"] = "BULLISH_DIVERGENCE"
        result["interpretation"] = "Price up + OI down = Short covering / Squeeze"
        result["strength"] = min(100, abs(oi_change) * 4)

    elif price_change < 0 and oi_change > 0:
        result["relationship"] = "BEARISH_DIVERGENCE"
        result["interpretation"] = "Price down + OI up = New short positions"
        result["strength"] = min(100, abs(oi_change) * 4)

    elif price_change < 0 and oi_change < 0:
        result["relationship"] = "BEARISH_ALIGNED"
        result["interpretation"] = "Price down + OI down = Long liquidation / Closing"
        result["strength"] = min(100, abs(oi_change) * 5)

    return result


# ============================================================
# FEATURE 3: LIQUIDITY SWEEP (BASIC)
# ============================================================

def calculate_liquidity_sweep(
    highs: List[float],
    lows: List[float],
    closes: List[float]
) -> Dict:
    """
    Detect liquidity sweep from price action.

    Returns:
        {
            "sweep_detected": bool,
            "sweep_type": str,
            "strength": float
        }
    """

    result = {
        "sweep_detected": False,
        "sweep_type": "NONE",
        "strength": 0.0
    }

    if len(closes) < 20:
        return result

    swing_highs = []
    swing_lows = []

    for i in range(2, len(highs) - 2):
        if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
            swing_highs.append(highs[i])

        if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
            swing_lows.append(lows[i])

    if not swing_highs and not swing_lows:
        return result

    last_close = closes[-1]
    last_high = highs[-1]
    last_low = lows[-1]

    if swing_highs:
        nearest_high = max([h for h in swing_highs if h < last_high], default=None)
        if nearest_high:
            if last_high > nearest_high and last_close < nearest_high:
                result["sweep_detected"] = True
                result["sweep_type"] = "BUY_SIDE_SWEEP"
                result["strength"] = min(100, (last_high - nearest_high) / nearest_high * 100)

    if swing_lows:
        nearest_low = min([l for l in swing_lows if l > last_low], default=None)
        if nearest_low:
            if last_low < nearest_low and last_close > nearest_low:
                result["sweep_detected"] = True
                result["sweep_type"] = "SELL_SIDE_SWEEP"
                result["strength"] = min(100, (nearest_low - last_low) / nearest_low * 100)

    return result


# ============================================================
# FEATURE 4: ORDER BOOK (NEW)
# ============================================================

def calculate_order_book_features(ob_data: Dict) -> Dict:
    """
    Extract order book features from collected data

    Returns:
        {
            "ob_imbalance": float,
            "ob_pressure": str,
            "ob_strength": float,
            "ob_wall_detected": bool,
            "ob_wall_side": str,
            "ob_spread": float
        }
    """

    result = {
        "ob_imbalance": 0.0,
        "ob_pressure": "NEUTRAL",
        "ob_strength": 0.0,
        "ob_wall_detected": False,
        "ob_wall_side": "NONE",
        "ob_spread": 0.0
    }

    if not ob_data:
        return result

    try:
        result["ob_imbalance"] = ob_data.get("imbalance", 0.0)
        result["ob_pressure"] = ob_data.get("pressure", "NEUTRAL")
        result["ob_strength"] = ob_data.get("strength", 0.0)
        result["ob_wall_detected"] = ob_data.get("wall_detected", False)
        result["ob_wall_side"] = ob_data.get("wall_side", "NONE")
        result["ob_spread"] = ob_data.get("spread", 0.0)

    except Exception as e:
        print("ORDER BOOK FEATURE ERROR:", e)

    return result


# ============================================================
# COLLECT ALL FEATURES
# ============================================================

def collect_features(
    symbol: str,
    timestamp: datetime,
    volume: float,
    volumes: List[float],
    oi: float,
    oi_change: float,
    price_change: float,
    highs: List[float],
    lows: List[float],
    closes: List[float],
    order_book: Dict = None
) -> Dict:
    """
    Collect all features without affecting the signal.
    """

    volume_accel = calculate_volume_acceleration(
        volumes,
        volume
    )

    oi_price = calculate_oi_price_relationship(
        oi,
        oi_change,
        price_change
    )

    sweep = calculate_liquidity_sweep(
        highs,
        lows,
        closes
    )

    ob_features = calculate_order_book_features(order_book or {})

    return {
        "timestamp": timestamp.isoformat(),
        "symbol": symbol,
        "volume_ratio": volume_accel["volume_ratio"],
        "volume_acceleration": volume_accel["acceleration"],
        "volume_spike": volume_accel["is_spike"],
        "volume_strength": volume_accel["strength"],
        "oi_relationship": oi_price["relationship"],
        "oi_interpretation": oi_price["interpretation"],
        "oi_strength": oi_price["strength"],
        "sweep_detected": sweep["sweep_detected"],
        "sweep_type": sweep["sweep_type"],
        "sweep_strength": sweep["strength"],
        "ob_imbalance": ob_features["ob_imbalance"],
        "ob_pressure": ob_features["ob_pressure"],
        "ob_strength": ob_features["ob_strength"],
        "ob_wall_detected": ob_features["ob_wall_detected"],
        "ob_wall_side": ob_features["ob_wall_side"],
        "ob_spread": ob_features["ob_spread"],
        "collected_at": datetime.now().isoformat()
    }


# ============================================================
# LOG TO CSV
# ============================================================

def log_features(data: Dict):
    """
    Save collected features to CSV file.
    """

    ensure_collector_dir()

    file_exists = os.path.exists(FEATURES_FILE)

    headers = [
        "timestamp",
        "symbol",
        "volume_ratio",
        "volume_acceleration",
        "volume_spike",
        "volume_strength",
        "oi_relationship",
        "oi_interpretation",
        "oi_strength",
        "sweep_detected",
        "sweep_type",
        "sweep_strength",
        "ob_imbalance",
        "ob_pressure",
        "ob_strength",
        "ob_wall_detected",
        "ob_wall_side",
        "ob_spread",
        "collected_at"
    ]

    try:

        with open(FEATURES_FILE, "a", newline="", encoding="utf-8") as f:

            writer = csv.DictWriter(f, fieldnames=headers)

            if not file_exists:
                writer.writeheader()

            writer.writerow(data)

    except Exception as e:

        print("FEATURE LOG ERROR:", e)


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("FEATURE COLLECTOR V1.1 — TEST")
    print("=" * 60)

    test_volumes = [100, 120, 110, 130, 150, 200, 180, 220, 250, 300]
    test_highs = [10, 10.5, 11, 10.8, 11.2, 11.5, 11.3, 11.6, 11.4, 11.7]
    test_lows = [9.5, 9.8, 10, 9.9, 10.2, 10.5, 10.3, 10.6, 10.4, 10.7]
    test_closes = [9.8, 10, 10.5, 10.2, 10.8, 11.2, 10.9, 11.3, 11, 11.4]

    test_ob = {
        "imbalance": 0.45,
        "pressure": "BUY",
        "strength": 72.5,
        "wall_detected": True,
        "wall_side": "BID",
        "spread": 0.0002
    }

    result = collect_features(
        symbol="BTCUSDT",
        timestamp=datetime.now(),
        volume=350,
        volumes=test_volumes,
        oi=1000000,
        oi_change=2.5,
        price_change=1.2,
        highs=test_highs,
        lows=test_lows,
        closes=test_closes,
        order_book=test_ob
    )

    print("\nCOLLECTED FEATURES:")
    print(json.dumps(result, indent=2))

    log_features(result)

    print("\n✅ FEATURES LOGGED TO:", FEATURES_FILE)

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)