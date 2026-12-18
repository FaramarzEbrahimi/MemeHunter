# ============================================================
# MEMEHUNTER V9
# WALL REMOVAL COLLECTOR V1.0
#
# Detect liquidity wall removal/changes
# Requires consecutive order book snapshots
# ============================================================

import os
import sys
import csv
import json
from datetime import datetime
from collections import deque
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from api.depth import get_depth
    DEPTH_AVAILABLE = True
except Exception as e:
    print("DEPTH IMPORT ERROR:", e)
    DEPTH_AVAILABLE = False


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(
    PROJECT_ROOT,
    "data"
)

COLLECTOR_DIR = os.path.join(
    DATA_DIR,
    "collector"
)

WALL_LOG_FILE = os.path.join(
    COLLECTOR_DIR,
    "wall_removal_log.csv"
)


# ============================================================
# INITIALIZE
# ============================================================

def ensure_collector_dir():
    if not os.path.exists(COLLECTOR_DIR):
        os.makedirs(COLLECTOR_DIR)


# ============================================================
# WALL DETECTOR
# ============================================================

class WallRemovalDetector:
    """
    Detect liquidity wall removal and changes.
    """

    def __init__(self, history_size=10, wall_threshold=3.0):
        self.history_size = history_size
        self.wall_threshold = wall_threshold
        self.wall_history = {}
        self.last_walls = {}

    def detect_walls(self, bids: List[List[float]], asks: List[List[float]]) -> Dict:
        """
        Detect walls in current order book.
        """
        result = {
            "bid_walls": [],
            "ask_walls": [],
            "bid_wall_detected": False,
            "ask_wall_detected": False
        }

        if not bids or not asks:
            return result

        try:
            bids_float = [[float(p), float(q)] for p, q in bids[:20]]
            asks_float = [[float(p), float(q)] for p, q in asks[:20]]

            # Detect bid walls
            if len(bids_float) > 2:
                avg_bid = sum(q for p, q in bids_float) / len(bids_float)
                for price, qty in bids_float:
                    if qty > avg_bid * self.wall_threshold:
                        result["bid_walls"].append({
                            "price": price,
                            "quantity": qty,
                            "ratio": qty / avg_bid
                        })
                        result["bid_wall_detected"] = True

            # Detect ask walls
            if len(asks_float) > 2:
                avg_ask = sum(q for p, q in asks_float) / len(asks_float)
                for price, qty in asks_float:
                    if qty > avg_ask * self.wall_threshold:
                        result["ask_walls"].append({
                            "price": price,
                            "quantity": qty,
                            "ratio": qty / avg_ask
                        })
                        result["ask_wall_detected"] = True

        except Exception as e:
            print("WALL DETECT ERROR:", e)

        return result

    def detect_removal(self, symbol: str, current_walls: Dict) -> Dict:
        """
        Detect wall removal by comparing with previous snapshots.
        """
        result = {
            "removal_detected": False,
            "removed_walls": [],
            "new_walls": [],
            "removal_type": "NONE"
        }

        key = symbol
        previous = self.last_walls.get(key, {})

        # Check bid walls removal
        current_bid_prices = set(w["price"] for w in current_walls.get("bid_walls", []))
        prev_bid_prices = set(w["price"] for w in previous.get("bid_walls", []))

        removed_bids = prev_bid_prices - current_bid_prices
        new_bids = current_bid_prices - prev_bid_prices

        # Check ask walls removal
        current_ask_prices = set(w["price"] for w in current_walls.get("ask_walls", []))
        prev_ask_prices = set(w["price"] for w in previous.get("ask_walls", []))

        removed_asks = prev_ask_prices - current_ask_prices
        new_asks = current_ask_prices - prev_ask_prices

        if removed_bids:
            result["removal_detected"] = True
            result["removed_walls"].append({
                "side": "BID",
                "prices": list(removed_bids)
            })
            result["removal_type"] = "BID_WALL_REMOVED"

        if removed_asks:
            result["removal_detected"] = True
            result["removed_walls"].append({
                "side": "ASK",
                "prices": list(removed_asks)
            })
            result["removal_type"] = "ASK_WALL_REMOVED"

        if new_bids:
            result["new_walls"].append({
                "side": "BID",
                "prices": list(new_bids)
            })

        if new_asks:
            result["new_walls"].append({
                "side": "ASK",
                "prices": list(new_asks)
            })

        if result["removal_detected"]:
            if removed_bids and removed_asks:
                result["removal_type"] = "BOTH_WALLS_REMOVED"
            elif removed_bids:
                result["removal_type"] = "BID_WALL_REMOVED"
            elif removed_asks:
                result["removal_type"] = "ASK_WALL_REMOVED"

        # Store current for next comparison
        self.last_walls[key] = current_walls

        return result


# ============================================================
# COLLECT WALL REMOVAL
# ============================================================

def collect_wall_removal(symbol: str) -> Dict:
    """
    Collect wall removal data for a symbol.
    """
    if not DEPTH_AVAILABLE:
        return {
            "symbol": symbol,
            "error": "DEPTH_NOT_AVAILABLE"
        }

    try:
        depth_data = get_depth(symbol, limit=20)

        if not depth_data or not depth_data.get("bids"):
            return {
                "symbol": symbol,
                "error": "NO_DEPTH_DATA"
            }

        bids = depth_data.get("bids", [])
        asks = depth_data.get("asks", [])

        detector = WallRemovalDetector()
        current_walls = detector.detect_walls(bids, asks)
        removal_analysis = detector.detect_removal(symbol, current_walls)

        result = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "bid_wall_detected": current_walls.get("bid_wall_detected", False),
            "ask_wall_detected": current_walls.get("ask_wall_detected", False),
            "bid_walls": current_walls.get("bid_walls", []),
            "ask_walls": current_walls.get("ask_walls", []),
            "removal_detected": removal_analysis.get("removal_detected", False),
            "removal_type": removal_analysis.get("removal_type", "NONE"),
            "removed_walls": removal_analysis.get("removed_walls", []),
            "new_walls": removal_analysis.get("new_walls", [])
        }

        # Log to CSV
        log_wall_removal(result)

        return result

    except Exception as e:
        return {
            "symbol": symbol,
            "error": str(e)
        }


# ============================================================
# LOG TO CSV
# ============================================================

def log_wall_removal(data: Dict):
    """
    Save wall removal data to CSV.
    """
    ensure_collector_dir()

    file_exists = os.path.exists(WALL_LOG_FILE)

    headers = [
        "timestamp",
        "symbol",
        "bid_wall_detected",
        "ask_wall_detected",
        "removal_detected",
        "removal_type",
        "bid_walls",
        "ask_walls",
        "removed_walls",
        "new_walls"
    ]

    try:
        with open(WALL_LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)

            if not file_exists:
                writer.writeheader()

            row = {
                "timestamp": data.get("timestamp", ""),
                "symbol": data.get("symbol", ""),
                "bid_wall_detected": data.get("bid_wall_detected", False),
                "ask_wall_detected": data.get("ask_wall_detected", False),
                "removal_detected": data.get("removal_detected", False),
                "removal_type": data.get("removal_type", "NONE"),
                "bid_walls": json.dumps(data.get("bid_walls", [])),
                "ask_walls": json.dumps(data.get("ask_walls", [])),
                "removed_walls": json.dumps(data.get("removed_walls", [])),
                "new_walls": json.dumps(data.get("new_walls", []))
            }

            writer.writerow(row)

    except Exception as e:
        print("WALL LOG ERROR:", e)


# ============================================================
# MAIN
# ============================================================

def collect_wall_features(symbol: str) -> Dict:
    """
    Main entry point for wall removal collection.
    """
    try:
        result = collect_wall_removal(symbol)
        return result
    except Exception as e:
        return {
            "symbol": symbol,
            "error": str(e)
        }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WALL REMOVAL COLLECTOR V1.0 — TEST")
    print("=" * 60)

    symbol = "BTCUSDT"
    result = collect_wall_features(symbol)

    print("\nRESULT:")
    for key, value in result.items():
        if key in ["bid_walls", "ask_walls", "removed_walls", "new_walls"]:
            print(f"  {key}: {json.dumps(value, indent=2)}")
        else:
            print(f"  {key}: {value}")