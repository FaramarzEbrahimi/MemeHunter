# ============================================================
# MEMEHUNTER V9
# SMART MONEY ENGINE V5
#
# FINAL SAFE ENGINE
#
# Features:
# - BOS
# - CHoCH
# - Liquidity Zones
# - Liquidity Sweep (V2 با Order Book)
# - Order Block
# - Fair Value Gap
# - ATR Dynamic Thresholds
#
# Compatible:
# - smart_money_filter
# - smart_money_adapter
# - smart_money_quality_engine
#
# RULES:
# - No architecture change
# - No Hunter Score change
# - Confirmation layer only
# ============================================================

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from api.binance_client import get_klines
from core.liquidity_sweep import LiquiditySweepDetector, check_liquidity_sweep
from core.orderbook_collector import get_order_book_collector

import time
import logging
logger = logging.getLogger(__name__)


# ============================================================
# SAFE HELPERS
# ============================================================

def safe_float(value, default=0):
    try:
        return float(value)
    except:
        return default


def fetch_klines(symbol, interval="5m", limit=100):
    try:
        if not symbol:
            return []
        data = get_klines(symbol=symbol, interval=interval, limit=limit)
        if not isinstance(data, list):
            return []
        return data
    except Exception as e:
        logger.error(f"Smart Money fetch error: {e}")
        return []


def calculate_atr(highs, lows, closes, period=14):
    """محاسبه ATR برای استفاده در تشخیص پویا"""
    if len(highs) < period + 1:
        return 0.0
    
    try:
        tr_list = []
        for i in range(1, min(len(highs), period + 1)):
            tr = max(
                highs[-i] - lows[-i],
                abs(highs[-i] - closes[-i-1]),
                abs(lows[-i] - closes[-i-1])
            )
            tr_list.append(tr)
        
        if not tr_list:
            return 0.0
        return sum(tr_list) / len(tr_list)
    except Exception as e:
        return 0.0


# ============================================================
# SWING DETECTION
# ============================================================

def detect_swings(highs, lows):
    swing_highs = []
    swing_lows = []

    for i in range(2, len(highs)-2):
        if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
            swing_highs.append({"index": i, "price": highs[i]})
        if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
            swing_lows.append({"index": i, "price": lows[i]})

    return swing_highs, swing_lows


# ============================================================
# STRUCTURE ENGINE
# ============================================================

def analyze_structure(highs, lows, closes, atr=None):
    trend = "NEUTRAL"
    bos = False
    choch = False

    if len(closes) < 20:
        return {"trend": trend, "bos": bos, "choch": choch}

    # استفاده از ATR برای آستانه پویا
    if atr is None or atr == 0:
        atr = calculate_atr(highs, lows, closes)
    
    # آستانه پویا بر اساس ATR (حداقل ۰.۵٪)
    price = closes[-1] if closes else 1
    threshold = max(0.005, (atr / price) * 0.5) if atr > 0 and price > 0 else 0.01

    previous_high = max(highs[:-5])
    previous_low = min(lows[:-5])

    # BOS با آستانه پویا
    if closes[-1] > previous_high * (1 + threshold):
        trend = "BULLISH"
        bos = True
    elif closes[-1] < previous_low * (1 - threshold):
        trend = "BEARISH"
        bos = True
    elif closes[-1] > closes[-10]:
        trend = "BULLISH"
        choch = True
    elif closes[-1] < closes[-10]:
        trend = "BEARISH"
        choch = True

    return {"trend": trend, "bos": bos, "choch": choch}


# ============================================================
# LIQUIDITY SWEEP (با Order Book)
# ============================================================

def detect_sweep(highs, lows, closes, swing_highs, swing_lows, orderbook_data=None):
    result = {
        "sweep": False,
        "type": None,
        "price": None,
        "strength": 0.0,
        "orderbook_confirmed": False
    }

    # استفاده از LiquiditySweepDetector جدید
    try:
        # ساخت DataFrame موقت
        import pandas as pd
        df = pd.DataFrame({
            'high': highs,
            'low': lows,
            'close': closes,
            'volume': [1000] * len(closes)  # حجم تخمینی
        })
        
        detector = LiquiditySweepDetector()
        signals = detector.detect_sweep(df, orderbook_data)
        
        if signals:
            latest = signals[-1]
            result = {
                "sweep": True,
                "type": latest.get('type', 'UNKNOWN'),
                "price": latest.get('sweep_high') or latest.get('sweep_low'),
                "strength": latest.get('strength', 0),
                "orderbook_confirmed": latest.get('orderbook_confirmed', False)
            }
    except Exception as e:
        logger.error(f"Sweep detection error: {e}")
        # Fallback به روش قبلی
        if swing_lows:
            level = swing_lows[-1]["price"]
            if lows[-1] < level and closes[-1] > level:
                return {
                    "sweep": True,
                    "type": "SELL_SIDE_SWEEP",
                    "price": lows[-1],
                    "strength": 0.5,
                    "orderbook_confirmed": False
                }

        if swing_highs:
            level = swing_highs[-1]["price"]
            if highs[-1] > level and closes[-1] < level:
                return {
                    "sweep": True,
                    "type": "BUY_SIDE_SWEEP",
                    "price": highs[-1],
                    "strength": 0.5,
                    "orderbook_confirmed": False
                }

    return result


# ============================================================
# ORDER BLOCK DETECTION
# ============================================================

def detect_order_blocks(opens, highs, lows, closes):
    bullish = []
    bearish = []

    for i in range(len(closes)-2, 1, -1):
        # Bullish Order Block
        if closes[i] < opens[i] and closes[i+1] > highs[i]:
            bullish.append({"index": i, "high": highs[i], "low": lows[i]})
            break

        # Bearish Order Block
        if closes[i] > opens[i] and closes[i+1] < lows[i]:
            bearish.append({"index": i, "high": highs[i], "low": lows[i]})
            break

    return {"bullish": bullish, "bearish": bearish}


# ============================================================
# FAIR VALUE GAP
# ============================================================

def detect_fvg(highs, lows, closes):
    bullish = []
    bearish = []

    for i in range(len(closes)-1, 2, -1):
        # Bullish FVG
        if lows[i] > highs[i-2]:
            bullish.append({"index": i, "top": lows[i], "bottom": highs[i-2]})
            break

        # Bearish FVG
        if highs[i] < lows[i-2]:
            bearish.append({"index": i, "top": lows[i-2], "bottom": highs[i]})
            break

    return {"bullish": bullish, "bearish": bearish}


# ============================================================
# MAIN SMART MONEY ENGINE
# ============================================================

def analyze_smart_money(
    symbol=None,
    interval="5m",
    limit=100,
    klines=None,
    use_orderbook=True
):
    try:
        if klines is None:
            klines = fetch_klines(symbol, interval, limit)

        if not klines:
            return {"error": "NO_DATA"}

        opens = []
        highs = []
        lows = []
        closes = []

        for candle in klines:
            opens.append(safe_float(candle[1]))
            highs.append(safe_float(candle[2]))
            lows.append(safe_float(candle[3]))
            closes.append(safe_float(candle[4]))

        if len(closes) < 20:
            return {"error": "INSUFFICIENT_DATA"}

        # دریافت داده‌های Order Book
        orderbook_data = None
        if use_orderbook and symbol:
            try:
                collector = get_order_book_collector(symbol, limit=10, auto_start=True)
                latest = collector.get_latest()
                if latest:
                    orderbook_data = {
                        'bids': latest.get('bids', []),
                        'asks': latest.get('asks', [])
                    }
            except Exception as e:
                logger.warning(f"OrderBook not available for {symbol}: {e}")

        # محاسبه ATR
        atr = calculate_atr(highs, lows, closes)

        swing_highs, swing_lows = detect_swings(highs, lows)
        structure = analyze_structure(highs, lows, closes, atr)
        sweep = detect_sweep(highs, lows, closes, swing_highs, swing_lows, orderbook_data)
        order_block = detect_order_blocks(opens, highs, lows, closes)
        fvg = detect_fvg(highs, lows, closes)

        # امتیازدهی
        score = 0
        reasons = []

        # ساختار (وزن: ۳۰)
        if structure["bos"]:
            score += 30
            reasons.append("BOS_CONFIRMED")
        elif structure["choch"]:
            score += 20
            reasons.append("CHoCH_CONFIRMED")

        # Sweep (وزن: ۳۰)
        if sweep["sweep"]:
            sweep_strength = sweep.get("strength", 0.5)
            score += int(30 * sweep_strength)
            reasons.append(sweep["type"])
            if sweep.get("orderbook_confirmed"):
                score += 10
                reasons.append("ORDERBOOK_CONFIRMED")

        # Order Block (وزن: ۲۰)
        if order_block["bullish"]:
            score += 20
            reasons.append("BULLISH_ORDER_BLOCK")
        if order_block["bearish"]:
            score += 20
            reasons.append("BEARISH_ORDER_BLOCK")

        # FVG (وزن: ۲۰)
        if fvg["bullish"]:
            score += 20
            reasons.append("BULLISH_FVG")
        if fvg["bearish"]:
            score += 20
            reasons.append("BEARISH_FVG")

        score = min(score, 100)

        bias = "NEUTRAL"
        if structure["trend"] == "BULLISH":
            bias = "LONG"
        elif structure["trend"] == "BEARISH":
            bias = "SHORT"

        # اگر Sweep قوی باشد، می‌تواند bias را تغییر دهد
        if sweep["sweep"] and sweep.get("strength", 0) > 0.7:
            if sweep["type"] == "SELL_SIDE_SWEEP":
                bias = "LONG"
            elif sweep["type"] == "BUY_SIDE_SWEEP":
                bias = "SHORT"

        return {
            "symbol": symbol,
            "interval": interval,
            "bias": bias,
            "smart_money_score": score,
            "confidence": min(100, score + 10 if sweep.get("orderbook_confirmed") else score),
            "smart_money_reasons": reasons,
            "structure": structure,
            "liquidity": {
                "high_liquidity": [x["price"] for x in swing_highs],
                "low_liquidity": [x["price"] for x in swing_lows]
            },
            "sweep": sweep,
            "order_block": order_block,
            "fvg": fvg,
            "atr": atr,
            "orderbook_used": orderbook_data is not None
        }

    except Exception as e:
        logger.error(f"Smart Money analysis error: {e}")
        return {"error": str(e)}


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("SMART MONEY ENGINE V5 — TEST")
    print("=" * 60)

    symbol = "BTCUSDT"
    result = analyze_smart_money(symbol, use_orderbook=True)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"\n📊 Smart Money Analysis for {symbol}")
        print(f"   Bias: {result['bias']}")
        print(f"   Score: {result['smart_money_score']}")
        print(f"   Confidence: {result['confidence']}")
        print(f"   Reasons: {result['smart_money_reasons']}")
        print(f"   Structure: {result['structure']}")
        print(f"   Sweep: {result['sweep']}")
        print(f"   Order Book Used: {result.get('orderbook_used', False)}")
        print(f"   ATR: {result.get('atr', 0):.4f}")

    print("\n✅ Test complete")