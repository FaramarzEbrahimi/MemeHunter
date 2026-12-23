# core/liquidity_sweep.py
# شناسایی و بهره‌برداری از الگوهای شکار نقدینگی
# نسخه V2 با پشتیبانی از Order Book و ATR پویا

import mini_pandas as pd
import mini_numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LiquiditySweepDetector:
    """
    تشخیص الگوهای شکار نقدینگی (Liquidity Sweep)
    
    ویژگی‌ها:
    - شکست سقف/کف قبلی با حجم بالا
    - بازگشت سریع به محدوده
    - شناسایی نواحی نقدینگی
    - امتیازدهی به کیفیت سیگنال
    - پشتیبانی از داده‌های Order Book
    - ATR پویا برای حداقل اندازه شکار
    """

    def __init__(self, config: Dict = None):
        self.config = config or {
            'lookback_bars': 20,
            'volume_threshold': 1.5,
            'return_threshold': 0.5,
            'sweep_confirmation': 0.6,
            'min_sweep_size': 0.02,  # پیش‌فرض، با ATR پویا جایگزین می‌شود
            'use_atr': True,          # استفاده از ATR پویا
            'atr_period': 14,
            'atr_multiplier': 1.5,
            'confirmation_bars': 2,   # تعداد کندل برای تأیید بازگشت
        }
        self.logger = logging.getLogger(__name__)

    def _calculate_atr(self, df: pd.DataFrame, idx: int, period: int = 14) -> float:
        """محاسبه ATR پویا"""
        if len(df) < period:
            return 0.0
        
        try:
            high = df['high'].iloc[max(0, idx-period):idx+1]
            low = df['low'].iloc[max(0, idx-period):idx+1]
            close = df['close'].iloc[max(0, idx-period):idx+1]
            
            if len(high) < 2:
                return 0.0
            
            tr = np.maximum(high.values[1:] - low.values[1:],
                           np.maximum(abs(high.values[1:] - close.values[:-1]),
                                     abs(low.values[1:] - close.values[:-1])))
            atr = np.mean(tr)
            return atr
        except Exception as e:
            return 0.0

    def _get_dynamic_sweep_size(self, df: pd.DataFrame, idx: int) -> float:
        """دریافت اندازه پویا برای شکار نقدینگی بر اساس ATR"""
        if not self.config.get('use_atr', True):
            return self.config['min_sweep_size']
        
        atr = self._calculate_atr(df, idx, self.config['atr_period'])
        if atr == 0:
            return self.config['min_sweep_size']
        
        price = df['close'].iloc[idx]
        atr_percent = atr / price if price > 0 else 0
        
        # حداقل ۰.۵٪ و حداکثر ۳٪
        dynamic_size = max(0.005, min(0.03, atr_percent * self.config['atr_multiplier']))
        return dynamic_size

    def detect_sweep(self, df: pd.DataFrame, orderbook_data: Optional[Dict] = None) -> List[Dict]:
        """
        تشخیص تمام الگوهای شکار نقدینگی در دیتاست
        
        Args:
            df: DataFrame با ستون‌های ['high', 'low', 'close', 'volume']
            orderbook_data: داده‌های Order Book برای تأیید (اختیاری)
            
        Returns:
            List of sweep signals
        """
        signals = []
        
        if len(df) < self.config['lookback_bars']:
            return signals
        
        for i in range(self.config['lookback_bars'], len(df)):
            sweep = self._check_single_sweep(df, i, orderbook_data)
            if sweep:
                signals.append(sweep)
        
        return signals

    def _check_single_sweep(self, df: pd.DataFrame, idx: int, orderbook_data: Optional[Dict] = None) -> Optional[Dict]:
        """بررسی یک کندل خاص برای شکار نقدینگی"""
        lookback = self.config['lookback_bars']
        confirmation_bars = self.config['confirmation_bars']
        
        # داده‌های گذشته
        recent_high = df['high'].iloc[idx-lookback:idx].max()
        recent_low = df['low'].iloc[idx-lookback:idx].min()
        
        current_high = df['high'].iloc[idx]
        current_low = df['low'].iloc[idx]
        current_close = df['close'].iloc[idx]
        current_volume = df['volume'].iloc[idx]
        
        # میانگین حجم
        avg_volume = df['volume'].iloc[idx-lookback:idx].mean()
        
        # اندازه پویا بر اساس ATR
        dynamic_size = self._get_dynamic_sweep_size(df, idx)
        
        # تشخیص شکار نقدینگی بالا (سقف شکنی)
        if current_high > recent_high * (1 + dynamic_size):
            # حجم بالا؟
            if current_volume > avg_volume * self.config['volume_threshold']:
                # بررسی بازگشت با چند کندل بعدی
                if idx + confirmation_bars < len(df):
                    # حداقل یکی از کندل‌های بعدی به زیر سطح برگردد
                    return_confirmed = False
                    for j in range(1, confirmation_bars + 1):
                        if df['close'].iloc[idx+j] < recent_high:
                            return_confirmed = True
                            break
                    
                    if return_confirmed:
                        # تأیید با Order Book (اگر موجود باشد)
                        ob_confirmed = self._verify_with_orderbook(orderbook_data, 'RESISTANCE', recent_high)
                        
                        return {
                            'type': 'RESISTANCE_SWEEP',
                            'index': idx,
                            'time': df.index[idx] if isinstance(df.index, pd.DatetimeIndex) else idx,
                            'symbol': df.get('symbol', 'UNKNOWN').iloc[idx] if 'symbol' in df.columns else 'UNKNOWN',
                            'sweep_level': recent_high,
                            'sweep_high': current_high,
                            'close': current_close,
                            'volume_ratio': current_volume / avg_volume,
                            'return_percent': (current_close - recent_high) / recent_high * 100,
                            'strength': self._calculate_strength(df, idx, 'RESISTANCE'),
                            'orderbook_confirmed': ob_confirmed,
                            'dynamic_size': dynamic_size
                        }
        
        # تشخیص شکار نقدینگی پایین (کف شکنی)
        if current_low < recent_low * (1 - dynamic_size):
            if current_volume > avg_volume * self.config['volume_threshold']:
                if idx + confirmation_bars < len(df):
                    return_confirmed = False
                    for j in range(1, confirmation_bars + 1):
                        if df['close'].iloc[idx+j] > recent_low:
                            return_confirmed = True
                            break
                    
                    if return_confirmed:
                        ob_confirmed = self._verify_with_orderbook(orderbook_data, 'SUPPORT', recent_low)
                        
                        return {
                            'type': 'SUPPORT_SWEEP',
                            'index': idx,
                            'time': df.index[idx] if isinstance(df.index, pd.DatetimeIndex) else idx,
                            'symbol': df.get('symbol', 'UNKNOWN').iloc[idx] if 'symbol' in df.columns else 'UNKNOWN',
                            'sweep_level': recent_low,
                            'sweep_low': current_low,
                            'close': current_close,
                            'volume_ratio': current_volume / avg_volume,
                            'return_percent': (recent_low - current_close) / recent_low * 100,
                            'strength': self._calculate_strength(df, idx, 'SUPPORT'),
                            'orderbook_confirmed': ob_confirmed,
                            'dynamic_size': dynamic_size
                        }
        
        return None

    def _verify_with_orderbook(self, orderbook_data: Optional[Dict], direction: str, level: float) -> bool:
        """تأیید Sweep با داده‌های Order Book"""
        if not orderbook_data:
            return False
        
        try:
            bids = orderbook_data.get('bids', [])
            asks = orderbook_data.get('asks', [])
            
            if direction == 'RESISTANCE':
                # بررسی وجود حجم فروش در سطح مقاومت
                for price, qty in asks[:5]:
                    if abs(price - level) / level < 0.001:  # ۰.۱٪ نزدیکی
                        if qty > 10:  # حجم قابل توجه
                            return True
            else:  # SUPPORT
                # بررسی وجود حجم خرید در سطح حمایت
                for price, qty in bids[:5]:
                    if abs(price - level) / level < 0.001:
                        if qty > 10:
                            return True
            return False
        except Exception as e:
            return False

    def _calculate_strength(self, df: pd.DataFrame, idx: int, direction: str) -> float:
        """محاسبه قدرت سیگنال (۰ تا ۱) با وزن‌های پویا"""
        lookback = self.config['lookback_bars']
        
        # ۱. نسبت حجم (وزن: ۳۵٪)
        avg_volume = df['volume'].iloc[idx-lookback:idx].mean()
        volume_ratio = df['volume'].iloc[idx] / avg_volume if avg_volume > 0 else 1
        volume_score = min(1.0, (volume_ratio - 1) / 3)  # 1x=0, 4x=1
        
        # ۲. اندازه شکار (وزن: ۲۵٪)
        dynamic_size = self._get_dynamic_sweep_size(df, idx)
        if direction == 'RESISTANCE':
            sweep_high = df['high'].iloc[idx]
            recent_high = df['high'].iloc[idx-lookback:idx].max()
            sweep_size = (sweep_high - recent_high) / recent_high if recent_high > 0 else 0
        else:
            sweep_low = df['low'].iloc[idx]
            recent_low = df['low'].iloc[idx-lookback:idx].min()
            sweep_size = (recent_low - sweep_low) / recent_low if recent_low > 0 else 0
        
        size_score = min(1.0, sweep_size / (dynamic_size * 2))
        
        # ۳. بازگشت قیمت (وزن: ۲۵٪)
        current_close = df['close'].iloc[idx]
        if direction == 'RESISTANCE':
            recent_high = df['high'].iloc[idx-lookback:idx].max()
            return_pct = (current_close - recent_high) / recent_high if recent_high > 0 else 0
        else:
            recent_low = df['low'].iloc[idx-lookback:idx].min()
            return_pct = (recent_low - current_close) / recent_low if recent_low > 0 else 0
        
        return_score = min(1.0, abs(return_pct) / 0.03)  # ۳٪ بازگشت = ۱
        
        # ۴. تأیید با کندل‌های بعدی (وزن: ۱۵٪)
        confirm_score = 0.5  # نیمه
        if idx + 2 < len(df):
            if direction == 'RESISTANCE':
                if df['close'].iloc[idx+1] < df['close'].iloc[idx] < df['high'].iloc[idx]:
                    confirm_score = 1.0
                elif df['close'].iloc[idx+1] < df['close'].iloc[idx]:
                    confirm_score = 0.8
            else:
                if df['close'].iloc[idx+1] > df['close'].iloc[idx] > df['low'].iloc[idx]:
                    confirm_score = 1.0
                elif df['close'].iloc[idx+1] > df['close'].iloc[idx]:
                    confirm_score = 0.8
        
        # وزن‌دهی نهایی
        weights = {
            'volume': 0.35,
            'size': 0.25,
            'return': 0.25,
            'confirm': 0.15
        }
        
        strength = (
            volume_score * weights['volume'] +
            size_score * weights['size'] +
            return_score * weights['return'] +
            confirm_score * weights['confirm']
        )
        
        return min(1.0, strength)

    def detect_sweep_sequence(self, df: pd.DataFrame, orderbook_data: Optional[Dict] = None) -> List[Dict]:
        """
        تشخیص زنجیره‌ای از Sweep ها
        مثلاً: Sweep بالا → برگشت → Sweep پایین → برگشت
        """
        signals = self.detect_sweep(df, orderbook_data)
        
        if len(signals) < 2:
            return signals
        
        sequences = []
        i = 0
        while i < len(signals) - 1:
            # بررسی دو Sweep متوالی با جهت مخالف
            if signals[i]['type'] != signals[i+1]['type']:
                # فاصله زمانی کمتر از ۱۰ کندل
                if abs(signals[i]['index'] - signals[i+1]['index']) <= 10:
                    sequences.append({
                        'type': 'SWEEP_SEQUENCE',
                        'first': signals[i],
                        'second': signals[i+1],
                        'strength': (signals[i]['strength'] + signals[i+1]['strength']) / 2,
                        'index': signals[i+1]['index']
                    })
                    i += 2
                    continue
            i += 1
        
        return sequences

    def get_signal_summary(self, df: pd.DataFrame, symbol: str = None, orderbook_data: Optional[Dict] = None) -> Dict:
        """دریافت خلاصه سیگنال‌ها برای یک نماد"""
        signals = self.detect_sweep(df, orderbook_data)
        sequences = self.detect_sweep_sequence(df, orderbook_data)
        
        if not signals:
            return {
                'symbol': symbol or 'UNKNOWN',
                'total_signals': 0,
                'strong_signals': 0,
                'avg_strength': 0,
                'sequences': 0,
                'recent_signals': []
            }
        
        strong = [s for s in signals if s['strength'] >= self.config['sweep_confirmation']]
        avg_strength = np.mean([s['strength'] for s in signals])
        
        return {
            'symbol': symbol or 'UNKNOWN',
            'total_signals': len(signals),
            'strong_signals': len(strong),
            'avg_strength': avg_strength,
            'sequences': len(sequences),
            'recent_signals': signals[-3:] if len(signals) >= 3 else signals,
            'recent_sequences': sequences[-2:] if len(sequences) >= 2 else sequences
        }


# ============================================================
# FUNCTIONS FOR STRATEGY USE
# ============================================================

def check_liquidity_sweep(df: pd.DataFrame, symbol: str = None, orderbook_data: Optional[Dict] = None) -> Dict:
    """تابع اصلی برای بررسی شکار نقدینگی"""
    detector = LiquiditySweepDetector()
    signals = detector.detect_sweep(df, orderbook_data)
    sequences = detector.detect_sweep_sequence(df, orderbook_data)
    
    if not signals:
        return {
            'has_sweep': False,
            'strength': 0,
            'type': None,
            'signal': None,
            'sequences': [],
            'sequence_detected': False
        }
    
    latest = signals[-1]
    
    return {
        'has_sweep': True,
        'strength': latest['strength'],
        'type': latest['type'],
        'signal': latest,
        'all_signals': signals,
        'sequences': sequences,
        'sequence_detected': len(sequences) > 0,
        'orderbook_confirmed': latest.get('orderbook_confirmed', False)
    }


def get_liquidity_levels(df: pd.DataFrame, lookback: int = 50) -> Dict:
    """شناسایی سطوح نقدینگی کلیدی"""
    if len(df) < lookback:
        return {'resistance': None, 'support': None}
    
    highs = df['high'].iloc[-lookback:]
    lows = df['low'].iloc[-lookback:]
    
    resistance = highs.max()
    support = lows.min()
    current_price = df['close'].iloc[-1]
    
    return {
        'resistance': resistance,
        'support': support,
        'current_price': current_price,
        'near_resistance': abs(current_price - resistance) / current_price < 0.03,
        'near_support': abs(current_price - support) / current_price < 0.03,
        'range_percent': (resistance - support) / support * 100 if support > 0 else 0
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("LIQUIDITY SWEEP DETECTOR V2 — TEST")
    print("=" * 60)
    
    np.random.seed(42)
    n_bars = 100
    price = 100 + np.cumsum(np.random.randn(n_bars) * 0.5)
    
    df = pd.DataFrame({
        'high': price + np.abs(np.random.randn(n_bars) * 0.3),
        'low': price - np.abs(np.random.randn(n_bars) * 0.3),
        'close': price + np.random.randn(n_bars) * 0.1,
        'volume': np.random.randint(1000, 5000, n_bars)
    })
    
    df.loc[80, 'high'] = 110
    df.loc[80, 'volume'] = 10000
    df.loc[80, 'close'] = 104
    
    # تست با Order Book ساختگی
    mock_orderbook = {
        'bids': [[103, 15], [102.5, 20], [102, 30]],
        'asks': [[110, 50], [111, 40], [112, 30]]
    }
    
    detector = LiquiditySweepDetector()
    signals = detector.detect_sweep(df, mock_orderbook)
    
    print(f"\n📊 Detected {len(signals)} sweep signals")
    
    if signals:
        for sig in signals[-3:]:
            print(f"\n   🔹 {sig['type']}")
            print(f"      Strength: {sig['strength']:.2f}")
            print(f"      Volume Ratio: {sig['volume_ratio']:.2f}")
            print(f"      Return: {sig['return_percent']:.2f}%")
            print(f"      OB Confirmed: {sig.get('orderbook_confirmed', False)}")
            print(f"      Dynamic Size: {sig.get('dynamic_size', 0):.4f}")
    
    # تست دنباله
    sequences = detector.detect_sweep_sequence(df, mock_orderbook)
    print(f"\n🔄 Detected {len(sequences)} sweep sequences")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)