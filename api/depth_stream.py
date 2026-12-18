# ============================================================
# MEMEHUNTER V9
# DEPTH STREAM HANDLER
#
# Receives Depth Stream from WebSocket
# Processes and stores order book data
# ============================================================

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import time
import logging
from typing import Dict, List, Optional, Callable
from datetime import datetime

from api.websocket_client import BinanceWebSocketClient, get_ws_client

logger = logging.getLogger(__name__)


class DepthStreamHandler:
    """
    Handles Binance Depth Stream
    - Receives real-time order book updates
    - Processes bids and asks
    - Stores in memory
    - Triggers callbacks on updates
    """

    def __init__(
        self,
        symbol: str,
        limit: int = 20,
        on_update: Optional[Callable] = None
    ):
        self.symbol = symbol
        self.limit = limit
        self.on_update = on_update
        
        self.bids = []      # [[price, qty], ...]
        self.asks = []      # [[price, qty], ...]
        self.last_update_id = None
        self.is_ready = False
        self.update_count = 0
        
        self.ws_client = get_ws_client()
        self.ws_client.on_message_callback = self._handle_message
        
        self.ws_client.subscribe_depth(symbol, limit)

    def _handle_message(self, data: Dict):
        try:
            if 'data' in data:
                depth_data = data.get('data', {})
                self._process_depth_data(depth_data)
            elif 'result' in data:
                logger.info(f"Subscription confirmed: {data}")
            elif 'error' in data:
                logger.error(f"WebSocket error: {data}")
        except Exception as e:
            logger.error(f"DepthStream handler error: {e}")

    def _process_depth_data(self, data: Dict):
        try:
            update_id = data.get('u')
            if not update_id:
                return
            
            if not self.last_update_id:
                self.last_update_id = update_id
                return
            
            if 'b' in data and data['b']:
                self._update_levels(self.bids, data['b'])
            
            if 'a' in data and data['a']:
                self._update_levels(self.asks, data['a'])
            
            self.last_update_id = update_id
            self.update_count += 1
            self.is_ready = True
            
            if self.on_update:
                self.on_update({
                    'symbol': self.symbol,
                    'bids': self.bids[:self.limit],
                    'asks': self.asks[:self.limit],
                    'timestamp': datetime.now().isoformat(),
                    'update_count': self.update_count
                })
                
        except Exception as e:
            logger.error(f"Process depth error: {e}")

    def _update_levels(self, levels: List, updates: List):
        for price, qty in updates:
            price = float(price)
            qty = float(qty)
            
            found = False
            for i, (p, q) in enumerate(levels):
                if p == price:
                    if qty == 0:
                        levels.pop(i)
                    else:
                        levels[i] = [price, qty]
                    found = True
                    break
            
            if not found and qty > 0:
                levels.append([price, qty])
                levels.sort(key=lambda x: x[0], reverse=True)
        
        if len(levels) > self.limit * 2:
            levels = levels[:self.limit]

    def get_snapshot(self) -> Dict:
        return {
            'symbol': self.symbol,
            'bids': self.bids[:self.limit],
            'asks': self.asks[:self.limit],
            'is_ready': self.is_ready,
            'update_count': self.update_count,
            'timestamp': datetime.now().isoformat()
        }

    def get_imbalance(self) -> float:
        if not self.is_ready or not self.bids or not self.asks:
            return 0.0
        
        bid_volume = sum(q for p, q in self.bids[:self.limit])
        ask_volume = sum(q for p, q in self.asks[:self.limit])
        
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
        imbalance = abs(self.get_imbalance())
        return min(100, imbalance * 100)

    def get_spread(self) -> float:
        if not self.is_ready or not self.bids or not self.asks:
            return 0.0
        
        best_bid = self.bids[0][0] if self.bids else 0
        best_ask = self.asks[0][0] if self.asks else 0
        
        return best_ask - best_bid if best_ask > best_bid else 0.0

    def get_top_levels(self) -> Dict:
        return {
            'top_bid': self.bids[0][0] if self.bids else 0.0,
            'top_ask': self.asks[0][0] if self.asks else 0.0
        }

    def close(self):
        try:
            self.ws_client.unsubscribe(f"{self.symbol.lower()}@depth{self.limit}@100ms")
        except:
            pass


_depth_handlers = {}

def get_depth_handler(
    symbol: str,
    limit: int = 20,
    on_update: Optional[Callable] = None
) -> DepthStreamHandler:
    key = f"{symbol}_{limit}"
    if key not in _depth_handlers:
        handler = DepthStreamHandler(symbol, limit, on_update)
        _depth_handlers[key] = handler
    return _depth_handlers[key]


if __name__ == "__main__":
    print("=" * 60)
    print("DEPTH STREAM TEST")
    print("=" * 60)
    
    def on_depth_update(data):
        print(f"\n📊 Depth Update for {data['symbol']}")
        if data['bids']:
            print(f"   Best Bid: {data['bids'][0]}")
        if data['asks']:
            print(f"   Best Ask: {data['asks'][0]}")
    
    ws = get_ws_client()
    ws.connect()
    
    time.sleep(3)
    
    handler = get_depth_handler("BTCUSDT", limit=5, on_update=on_depth_update)
    
    print("\n⏳ Listening for 30 seconds...")
    print("   (If no data, check your VPN)\n")
    
    time.sleep(30)
    
    snapshot = handler.get_snapshot()
    print(f"\n📸 Final Snapshot:")
    print(f"   Bids (top 3): {snapshot['bids'][:3]}")
    print(f"   Asks (top 3): {snapshot['asks'][:3]}")
    print(f"   Updates: {snapshot['update_count']}")
    print(f"   Imbalance: {handler.get_imbalance():.3f}")
    print(f"   Pressure: {handler.get_pressure()}")
    print(f"   Strength: {handler.get_strength():.1f}")
    
    handler.close()
    ws.disconnect()
    
    print("\n✅ Test complete")