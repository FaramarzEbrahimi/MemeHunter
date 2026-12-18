# ============================================================
# MEMEHUNTER V9
# WEBSOCKET CLIENT
#
# Binance Futures WebSocket
# - Depth Stream (100ms)
# - Auto Reconnect
# - Increased Timeout (VPN Support)
# ============================================================

import json
import time
import threading
import logging
from typing import Dict, Callable, Optional

try:
    import websocket
except ImportError:
    print("ERROR: websocket-client not installed. Run: pip install websocket-client")
    raise

logger = logging.getLogger(__name__)


# ============================================================
# WEBSOCKET CONFIG
# ============================================================

BINANCE_WS_FUTURES_URL = "wss://fstream.binance.com/ws"


# ============================================================
# WEBSOCKET CLIENT
# ============================================================

class BinanceWebSocketClient:
    """
    Binance Futures WebSocket Client
    """

    def __init__(
        self,
        on_message: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
        on_close: Optional[Callable] = None,
        on_open: Optional[Callable] = None,
        auto_reconnect: bool = True,
        reconnect_delay: int = 10
    ):
        self.ws = None
        self.thread = None
        self.running = False
        self.connected = False
        self.subscriptions = []
        
        self.on_message_callback = on_message
        self.on_error_callback = on_error
        self.on_close_callback = on_close
        self.on_open_callback = on_open
        
        self.auto_reconnect = auto_reconnect
        self.reconnect_delay = reconnect_delay

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            if self.on_message_callback:
                self.on_message_callback(data)
        except Exception as e:
            logger.error(f"WebSocket message error: {e}")

    def _on_error(self, ws, error):
        logger.error(f"WebSocket error: {error}")
        if self.on_error_callback:
            self.on_error_callback(error)

    def _on_close(self, ws, close_status_code, close_msg):
        self.connected = False
        logger.warning(f"WebSocket closed: {close_status_code} - {close_msg}")
        
        if self.on_close_callback:
            self.on_close_callback(close_status_code, close_msg)
        
        if self.auto_reconnect and self.running:
            self._reconnect()

    def _on_open(self, ws):
        self.connected = True
        logger.info("WebSocket connected")
        
        for stream in self.subscriptions:
            self.subscribe(stream)
        
        if self.on_open_callback:
            self.on_open_callback()

    def _reconnect(self):
        if not self.running:
            return
        
        logger.info(f"Reconnecting in {self.reconnect_delay} seconds...")
        time.sleep(self.reconnect_delay)
        
        if self.running:
            self.connect()

    def connect(self):
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
        
        self.running = True
        
        self.ws = websocket.WebSocketApp(
            BINANCE_WS_FUTURES_URL,
            on_open=self._on_open,
            on_message=self._on_message,
            on_error=self._on_error,
            on_close=self._on_close
        )
        
        self.thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        self.thread.start()

    def disconnect(self):
        self.running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
        self.connected = False

    def subscribe(self, stream: str):
        if not stream:
            return
        
        if stream not in self.subscriptions:
            self.subscriptions.append(stream)
        
        if self.connected and self.ws:
            try:
                subscribe_msg = {
                    "method": "SUBSCRIBE",
                    "params": [stream],
                    "id": int(time.time() * 1000)
                }
                self.ws.send(json.dumps(subscribe_msg))
                logger.info(f"Subscribed to: {stream}")
            except Exception as e:
                logger.error(f"Subscribe error: {e}")

    def unsubscribe(self, stream: str):
        if stream in self.subscriptions:
            self.subscriptions.remove(stream)
        
        if self.connected and self.ws:
            try:
                unsubscribe_msg = {
                    "method": "UNSUBSCRIBE",
                    "params": [stream],
                    "id": int(time.time() * 1000)
                }
                self.ws.send(json.dumps(unsubscribe_msg))
                logger.info(f"Unsubscribed from: {stream}")
            except Exception as e:
                logger.error(f"Unsubscribe error: {e}")

    def subscribe_depth(self, symbol: str, limit: int = 20):
        stream = f"{symbol.lower()}@depth{limit}@100ms"
        self.subscribe(stream)

    def subscribe_trade(self, symbol: str):
        stream = f"{symbol.lower()}@trade"
        self.subscribe(stream)

    def subscribe_kline(self, symbol: str, interval: str = "5m"):
        stream = f"{symbol.lower()}@kline_{interval}"
        self.subscribe(stream)

    def is_connected(self) -> bool:
        return self.connected and self.running


# ============================================================
# SINGLETON
# ============================================================

_ws_client = None

def get_ws_client() -> BinanceWebSocketClient:
    global _ws_client
    if _ws_client is None:
        _ws_client = BinanceWebSocketClient()
    return _ws_client


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WEBSOCKET CLIENT TEST")
    print("=" * 60)
    
    def on_message(data):
        if 'data' in data:
            print(f"✅ Received: {data.get('data', {}).get('s', 'UNKNOWN')}")
        elif 'result' in data:
            print(f"✅ Subscription confirmed: {data}")
    
    client = get_ws_client()
    client.on_message_callback = on_message
    client.connect()
    
    time.sleep(3)
    
    client.subscribe_depth("BTCUSDT", limit=5)
    
    print("Listening for 30 seconds...")
    print("(If no data, check your VPN connection)")
    time.sleep(30)
    
    client.disconnect()
    print("\nTest complete")