# ============================================================
# api/agg_trade.py
# دریافت داده‌های معاملات تجمیعی (aggTrade) از بایننس
# ============================================================

from api.binance_client import safe_request
from typing import List, Dict

def get_recent_trades(symbol: str, limit: int = 50) -> List[Dict]:
    """
    دریافت آخرین معاملات انجام شده برای یک نماد
    
    Args:
        symbol: نام ارز (مثلاً BTCUSDT)
        limit: تعداد معاملات (حداکثر ۱۰۰۰)
    
    Returns:
        لیستی از معاملات با فیلدهای:
        - price: قیمت
        - qty: حجم
        - time: زمان
        - isBuyerMaker: True یعنی فروشنده سفارش داده (فروش)
    """
    try:
        data = safe_request(
            "/fapi/v1/aggTrades",
            params={
                "symbol": symbol,
                "limit": limit
            }
        )
        
        if not data or not isinstance(data, list):
            return []
        
        trades = []
        for item in data:
            trades.append({
                "price": float(item.get("p", 0)),
                "quantity": float(item.get("q", 0)),
                "time": item.get("T", 0),
                "is_buyer_maker": item.get("m", False)  # True = فروش
            })
        
        return trades
        
    except Exception as e:
        print(f"AGG TRADE ERROR for {symbol}: {e}")
        return []