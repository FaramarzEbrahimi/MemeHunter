# ============================================================
# MEMEHUNTER V9
# ORDER BOOK COLLECTOR V2.1
#
# Collect and analyze order book data
# FIX: Added stop mechanism to prevent background polling
# FIX: Proper cleanup after scan
# ============================================================

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import csv
import time
import threading
import logging
from datetime import datetime
from typing import Dict, List, Optional

from api.rest_depth import get_rest_depth, RestDepthCollector

logger = logging.getLogger(__name__)


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
COLLECTOR_DIR = os.path.join(DATA_DIR, "collector")
DEPTH_LOG_FILE = os.path.join(COLLECTOR_DIR, "depth_log.csv")
FEATURES_LOG_FILE = os.path.join(COLLECTOR_DIR, "features_log.csv")


# ============================================================
# INITIALIZE
# ============================================================

def ensure_collector_dir():
    if not os.path.exists(COLLECTOR_DIR):
        os.makedirs(COLLECTOR_DIR)


# ============================================================
# ORDER BOOK ANALYZER
# ============================================================

def analyze_order_book(bids: List, asks: List) -> Dict:
    """
    Analyze order book data and extract features
    """
    result = {
        "bid_volume": 0.0,
        "ask_volume": 0.0,
        "imbalance": 0.0,
        "pressure": "NEUTRAL",
        "strength": 0.0,
        "wall_detected": False,
        "wall_side": "NONE",
        "spread": 0.0,
        "top_bid": 0.0,
        "top_ask": 0.0
    }

    if not bids or not asks:
        return result

    try:
        # Total volumes
        bid_volume = sum(q for p, q in bids)
        ask_volume = sum(q for p, q in asks)

        result["bid_volume"] = round(bid_volume, 4)
        result["ask_volume"] = round(ask_volume, 4)

        # Top levels
        result["top_bid"] = bids[0][0] if bids else 0.0
        result["top_ask"] = asks[0][0] if asks else 0.0
        result["spread"] = round(result["top_ask"] - result["top_bid"], 8)

        # Imbalance
        total = bid_volume + ask_volume
        if total > 0:
            imbalance = (bid_volume - ask_volume) / total
            result["imbalance"] = round(imbalance, 4)

            if imbalance > 0.3:
                result["pressure"] = "BUY"
                result["strength"] = min(100, (imbalance / 1.0) * 100)
            elif imbalance < -0.3:
                result["pressure"] = "SELL"
                result["strength"] = min(100, (-imbalance / 1.0) * 100)
            else:
                result["pressure"] = "NEUTRAL"
                result["strength"] = 50

        # Wall detection
        if len(bids) > 2:
            avg_bid = bid_volume / len(bids)
            for price, qty in bids:
                if qty > avg_bid * 3:
                    result["wall_detected"] = True
                    result["wall_side"] = "BID"
                    break

        if not result["wall_detected"] and len(asks) > 2:
            avg_ask = ask_volume / len(asks)
            for price, qty in asks:
                if qty > avg_ask * 3:
                    result["wall_detected"] = True
                    result["wall_side"] = "ASK"
                    break

    except Exception as e:
        logger.error(f"Order book analyze error: {e}")

    return result


# ============================================================
# ORDER BOOK COLLECTOR
# ============================================================

class OrderBookCollector:
    """
    Collects and logs order book data using REST polling
    """

    def __init__(
        self,
        symbol: str,
        limit: int = 20,
        poll_interval: float = 3.0,
        log_to_csv: bool = True
    ):
        self.symbol = symbol
        self.limit = limit
        self.log_to_csv = log_to_csv
        self.running = False
        self.thread = None
        
        self.collector: Optional[RestDepthCollector] = None
        self.last_data = None
        
        ensure_collector_dir()

    def _on_depth_update(self, data: Dict):
        """Callback when depth data updates"""
        try:
            bids = data.get('bids', [])
            asks = data.get('asks', [])
            
            # Analyze
            analysis = analyze_order_book(bids, asks)
            
            result = {
                "symbol": self.symbol,
                "timestamp": datetime.now().isoformat(),
                **analysis,
                "update_count": data.get('update_count', 0)
            }
            
            self.last_data = result
            
            # Log to CSV
            if self.log_to_csv:
                self._log_depth(result)
                
        except Exception as e:
            logger.error(f"Depth update error: {e}")

    def _log_depth(self, data: Dict):
        """Save depth data to CSV"""
        try:
            file_exists = os.path.exists(DEPTH_LOG_FILE)
            
            headers = [
                "timestamp", "symbol", "bid_volume", "ask_volume",
                "imbalance", "pressure", "strength", "wall_detected",
                "wall_side", "spread", "top_bid", "top_ask", "update_count"
            ]
            
            with open(DEPTH_LOG_FILE, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                if not file_exists:
                    writer.writeheader()
                
                row = {k: data.get(k, "") for k in headers}
                writer.writerow(row)
                
        except Exception as e:
            logger.error(f"Depth log error: {e}")

    def start(self):
        """Start collecting"""
        if self.running:
            return
        
        self.running = True
        
        # Create REST depth collector
        self.collector = get_rest_depth(
            symbol=self.symbol,
            limit=self.limit,
            poll_interval=3.0,
            on_update=self._on_depth_update,
            auto_start=True
        )
        
        logger.debug(f"OrderBookCollector started for {self.symbol}")

    def stop(self):
        """Stop collecting and cleanup"""
        self.running = False
        
        if self.collector:
            try:
                self.collector.stop()
            except:
                pass
            self.collector = None
        
        logger.debug(f"OrderBookCollector stopped for {self.symbol}")

    def get_latest(self) -> Dict:
        """Get latest data"""
        return self.last_data or {}

    def get_snapshot(self) -> Dict:
        """Get current snapshot"""
        if self.collector:
            return self.collector.get_snapshot()
        return {}


# ============================================================
# SINGLETON FACTORY
# ============================================================

_collectors = {}

def get_order_book_collector(
    symbol: str,
    limit: int = 20,
    poll_interval: float = 3.0,
    log_to_csv: bool = True,
    auto_start: bool = True
) -> OrderBookCollector:
    """Get or create collector for symbol"""
    key = f"{symbol}_{limit}"
    
    if key not in _collectors:
        collector = OrderBookCollector(symbol, limit, poll_interval, log_to_csv)
        _collectors[key] = collector
        if auto_start:
            collector.start()
    
    return _collectors[key]


def stop_all_collectors():
    """Stop all collectors - call this after scan"""
    for key, collector in list(_collectors.items()):
        try:
            collector.stop()
        except:
            pass
    _collectors.clear()
    logger.info("All OrderBook collectors stopped")


# ============================================================
# MAIN ENTRY (برای استفاده در ربات)
# ============================================================

def collect_order_book_features(symbol: str) -> Dict:
    """
    Main entry point for order book collection
    Returns latest features without blocking
    """
    collector = get_order_book_collector(symbol, auto_start=True)
    return collector.get_latest()