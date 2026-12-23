# ============================================================
# MEMEHUNTER V9
# LIQUIDATION ENGINE V4
#
# Detect liquidation pressure using:
# - Price movement
# - Volume spikes
# - ATR-based thresholds
# - Multi-candle analysis
# - Cumulative pressure detection
# ============================================================

import mini_pandas as pd
import mini_numpy as np
from typing import Dict, List, Optional


def calculate_atr(df: pd.DataFrame, period: int = 14) -> float:
    """Calculate ATR for dynamic thresholds"""
    if len(df) < period:
        return 0.0
    
    try:
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        tr_list = []
        for i in range(1, min(len(high), period + 1)):
            tr = max(
                high[-i] - low[-i],
                abs(high[-i] - close[-i-1]),
                abs(low[-i] - close[-i-1])
            )
            tr_list.append(tr)
        
        if not tr_list:
            return 0.0
        return float(np.mean(tr_list))
    except:
        return 0.0


def detect_liquidation_pressure(df: pd.DataFrame) -> Dict:
    """
    Detect liquidation pressure with improved logic
    
    Args:
        df: DataFrame with columns ['high', 'low', 'close', 'volume']
    
    Returns:
        Dict with side, score, reasons, and details
    """
    result = {
        "side": None,
        "score": 0,
        "reasons": [],
        "details": {
            "price_change": 0.0,
            "volume_change": 0.0,
            "atr": 0.0,
            "cumulative_score": 0,
            "consecutive_candles": 0
        }
    }

    if df is None or len(df) < 30:
        return result

    try:
        # ====================================================
        # 1. Calculate ATR for dynamic thresholds
        # ====================================================
        atr = calculate_atr(df, 14)
        current_price = float(df['close'].iloc[-1])
        
        if atr == 0:
            atr = current_price * 0.01  # fallback: 1% of price
        
        atr_percent = (atr / current_price) * 100 if current_price > 0 else 1.0
        
        result["details"]["atr"] = round(atr, 8)
        
        # ====================================================
        # 2. Multi-candle analysis (last 10 candles)
        # ====================================================
        
        lookback = min(10, len(df) - 1)
        price_changes = []
        volume_ratios = []
        
        for i in range(1, lookback + 1):
            idx = -i
            prev_idx = -(i + 1)
            
            prev_close = float(df['close'].iloc[prev_idx]) if abs(prev_idx) <= len(df) else 0
            current_close = float(df['close'].iloc[idx])
            prev_volume = float(df['volume'].iloc[prev_idx]) if abs(prev_idx) <= len(df) else 0
            current_volume = float(df['volume'].iloc[idx])
            
            if prev_close == 0:
                continue
            
            price_change = ((current_close - prev_close) / prev_close) * 100
            volume_ratio = current_volume / prev_volume if prev_volume > 0 else 1.0
            
            price_changes.append(price_change)
            volume_ratios.append(volume_ratio)
        
        if not price_changes:
            return result
        
        # ====================================================
        # 3. Calculate cumulative metrics
        # ====================================================
        
        avg_price_change = np.mean(price_changes)
        max_price_change = max(price_changes, key=abs)
        avg_volume_ratio = np.mean(volume_ratios)
        max_volume_ratio = max(volume_ratios)
        
        # Consecutive candles in same direction
        consecutive = 0
        for change in price_changes:
            if change > 0:
                consecutive += 1
            else:
                break
        
        result["details"]["price_change"] = round(avg_price_change, 2)
        result["details"]["volume_change"] = round(max_volume_ratio, 2)
        result["details"]["consecutive_candles"] = consecutive
        
        # ====================================================
        # 4. Dynamic thresholds based on ATR
        # ====================================================
        
        # Price threshold: 1.5x ATR for strong moves
        price_threshold = max(0.5, atr_percent * 1.5)
        
        # Volume threshold: 1.5x average (or 2x for strong)
        volume_threshold = 1.5
        
        # ====================================================
        # 5. Detect LONG liquidation (price down, volume up)
        # ====================================================
        
        long_score = 0
        long_reasons = []
        
        # Condition 1: Strong downward move
        if avg_price_change < -price_threshold:
            long_score += 20
            long_reasons.append(f"Price down {abs(avg_price_change):.2f}%")
        
        # Condition 2: High volume during drop
        if max_volume_ratio > volume_threshold:
            long_score += 15
            long_reasons.append(f"Volume spike: {max_volume_ratio:.2f}x")
        
        # Condition 3: Consecutive down candles
        if consecutive >= 3 and avg_price_change < -price_threshold * 0.5:
            long_score += 15
            long_reasons.append(f"Consecutive down: {consecutive} candles")
        
        # Condition 4: Recent close near low (wick detection)
        try:
            last_candle = df.iloc[-1]
            high = float(last_candle['high'])
            low = float(last_candle['low'])
            close = float(last_candle['close'])
            if high > low:
                wick_percent = ((high - close) / (high - low)) * 100
                if wick_percent > 60:
                    long_score += 10
                    long_reasons.append(f"Long wick: {wick_percent:.0f}%")
        except:
            pass
        
        # Condition 5: Cumulative pressure
        if avg_volume_ratio > 1.3 and avg_price_change < -price_threshold * 0.7:
            long_score += 10
            long_reasons.append("Cumulative selling pressure")
        
        # ====================================================
        # 6. Detect SHORT liquidation (price up, volume up)
        # ====================================================
        
        short_score = 0
        short_reasons = []
        
        # Condition 1: Strong upward move
        if avg_price_change > price_threshold:
            short_score += 20
            short_reasons.append(f"Price up {abs(avg_price_change):.2f}%")
        
        # Condition 2: High volume during rise
        if max_volume_ratio > volume_threshold:
            short_score += 15
            short_reasons.append(f"Volume spike: {max_volume_ratio:.2f}x")
        
        # Condition 3: Consecutive up candles
        if consecutive >= 3 and avg_price_change > price_threshold * 0.5:
            short_score += 15
            short_reasons.append(f"Consecutive up: {consecutive} candles")
        
        # Condition 4: Recent close near high (wick detection)
        try:
            last_candle = df.iloc[-1]
            high = float(last_candle['high'])
            low = float(last_candle['low'])
            close = float(last_candle['close'])
            if high > low:
                wick_percent = ((close - low) / (high - low)) * 100
                if wick_percent > 60:
                    short_score += 10
                    short_reasons.append(f"Short wick: {wick_percent:.0f}%")
        except:
            pass
        
        # Condition 5: Cumulative pressure
        if avg_volume_ratio > 1.3 and avg_price_change > price_threshold * 0.7:
            short_score += 10
            short_reasons.append("Cumulative buying pressure")
        
        # ====================================================
        # 7. Final decision
        # ====================================================
        
        if long_score > short_score and long_score >= 25:
            result["side"] = "LONG"
            result["score"] = min(long_score, 100)
            result["reasons"] = long_reasons
            result["details"]["cumulative_score"] = long_score
            
        elif short_score > long_score and short_score >= 25:
            result["side"] = "SHORT"
            result["score"] = min(short_score, 100)
            result["reasons"] = short_reasons
            result["details"]["cumulative_score"] = short_score
        
        # ====================================================
        # 8. Add confidence level
        # ====================================================
        
        if result["score"] >= 60:
            result["confidence"] = "HIGH"
        elif result["score"] >= 35:
            result["confidence"] = "MEDIUM"
        else:
            result["confidence"] = "LOW"

    except Exception as e:
        result["reasons"].append(f"ERROR: {str(e)}")
        result["score"] = 0

    return result


# ============================================================
# SIMPLE WRAPPER FOR BACKWARD COMPATIBILITY
# ============================================================

def detect_liquidation_pressure_simple(df: pd.DataFrame) -> Dict:
    """
    Simple wrapper for backward compatibility
    Returns same format as original
    """
    result = detect_liquidation_pressure(df)
    
    return {
        "side": result.get("side"),
        "score": result.get("score", 0),
        "reasons": result.get("reasons", [])
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("LIQUIDATION ENGINE V4 - TEST")
    print("=" * 60)
    
    # Create sample data
    np.random.seed(42)
    n_bars = 50
    price = 100 + np.cumsum(np.random.randn(n_bars) * 0.5)
    
    df = pd.DataFrame({
        'high': price + np.abs(np.random.randn(n_bars) * 0.3),
        'low': price - np.abs(np.random.randn(n_bars) * 0.3),
        'close': price + np.random.randn(n_bars) * 0.1,
        'volume': np.random.randint(1000, 5000, n_bars)
    })
    
    # Add a liquidation scenario
    df.loc[-5:, 'close'] = df.loc[-5:, 'close'] - 3  # Price drop
    df.loc[-5:, 'volume'] = df.loc[-5:, 'volume'] * 3  # Volume spike
    
    result = detect_liquidation_pressure(df)
    
    print(f"\n📊 Liquidation Analysis:")
    print(f"   Side: {result.get('side')}")
    print(f"   Score: {result.get('score')}")
    print(f"   Confidence: {result.get('confidence')}")
    print(f"   Reasons: {result.get('reasons')}")
    print(f"   Details: {result.get('details')}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)