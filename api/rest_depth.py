# ============================================================
# MEMEHUNTER V9
# REST DEPTH COLLECTOR
#
# FIX: Poll interval 3 seconds (balanced)
# ============================================================

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
import threading
import logging
from typing import Dict, List, Optional, Callable
from datetime import datetime

from api.binance_client import safe_request

logger = logging.getLogger(__name__)


class RestDepthCollector:

    def __init__(
        self,
        symbol: str,
        limit: int = 20,
        poll_interval: float = 3.0,
        on_update: Optional[Callable] = None
    ):
        self.symbol = symbol
        self.limit = limit
        self.poll_interval = poll_interval
        self.on_update = on_update
        
        self.bids = []
        self.asks = []
        self.is_ready = False
        self.update_count = 0
        self.running = False
        self.thread = None
        self.error_count = 0

        self._fetch_depth()

    def _fetch_depth(self) -> bool:
        try:
            data = safe_request(
                "/fapi/v1/depth",
                params={"symbol": self.symbol, "limit": self.limit},
                timeout=20
            )
            
            if not data or "bids" not in data:
                self.error_count += 1
                return False
            
            self.bids = [[float(p), float(q)] for p, q in data.get("bids", [])]
            self.asks = [[float(p), float(q)] for p, q in data.get("asks", [])]
            
            self.is_ready = True
            self.update_count += 1
            self.error_count = 0
            
            if self.on_update:
                self.on_update({
                    'symbol': self.symbol,
                    'bids': self.bids,
                    'asks': self.asks,
                    'timestamp': datetime.now().isoformat(),
                    'update_count': self.update_count
                })
            
            return True
            
        except Exception as e:
            self.error_count += 1
            logger.debug(f"REST Depth error for {self.symbol}: {e}")
            return False

    def _poll_loop(self):
        while self.running:
            try:
                self._fetch_depth()
            except Exception as e:
                logger.error(f"Poll loop error: {e}")
            
            # If many errors, slow down
            wait = self.poll_interval * (1 + min(self.error_count, 5) * 0.5)
            time.sleep(wait)

    def start(self):
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._poll_loop, daemon=True)
        self.thread.start()
        logger.debug(f"REST Depth polling started for {self.symbol}")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.debug(f"REST Depth polling stopped for {self.symbol}")

    def get_snapshot(self) -> Dict:
        return {
            'symbol': self.symbol,
            'bids': self.bids,
            'asks': self.asks,
            'is_ready': self.is_ready,
            'update_count': self.update_count,
            'timestamp': datetime.now().isoformat()
        }

    def get_imbalance(self) -> float:
        if not self.is_ready or not self.bids or not self.asks:
            return 0.0
        
        bid_volume = sum(q for p, q in self.bids)
        ask_volume = sum(q for p, q in self.asks)
        
        if bid_volume + ask_volume == 0:
            return 0.0
        
        return (bid_volume - ask_volume) / (bid_volume + ask_volume)

    def get_pressure(self) -> str:
        imbalance = self.get_imbalance()
        if imbalance > 0.3:
            return "BUY"
        elif imbalance < -0.3:
            return "SELL"
        return "NEUTRAL"

    def get_strength(self) -> float:
        return min(100, abs(self.get_imbalance()) * 100)

    def get_spread(self) -> float:
        if not self.is_ready or not self.bids or not self.asks:
            return 0.0
        
        best_bid = self.bids[0][0] if self.bids else 0
        best_ask = self.asks[0][0] if self.asks else 0
        
        return best_ask - best_bid if best_ask > best_bid else 0.0


_collectors = {}

def get_rest_depth(
    symbol: str,
    limit: int = 20,
    poll_interval: float = 3.0,
    on_update: Optional[Callable] = None,
    auto_start: bool = True
) -> RestDepthCollector:
    key = f"{symbol}_{limit}"
    
    if key not in _collectors:
        collector = RestDepthCollector(symbol, limit, poll_interval, on_update)
        _collectors[key] = collector
        if auto_start:
            collector.start()
    
    return _collectors[key]