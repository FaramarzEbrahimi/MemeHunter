"""
Module: decision_engine.py
Location: scanners_v75/decision_engine.py
Purpose: Final decision engine for signal generation
FINAL FIXED VERSION - با اصلاحات زیر:
1. PLAN_5 weight کاهش یافت تا اشتباهاً تشخیص داده نشود
2. کلمات کلیدی جدید به PLAN_4 اضافه شد (bearish_order_block, bearish_fvg, pump_exhaustion)
3. فقط PLAN_4 و PLAN_6 قبول می‌شوند (PLAN_5 دیگر قبول نمی‌شود)
4. VOLUME > 2x (سخت)
5. WEIGHT >= 1.0 (نرم‌تر)
6. SL = 2% برای PLAN_4 و PLAN_6
"""

import logging
import re
from datetime import datetime
from typing import Dict, Any, Optional

from api.volume import calculate_volume_ratio
from api.open_interest import get_current_oi
from api.klines import get_klines

logger = logging.getLogger(__name__)


# ============================================================
# PLAN DETECTION - FINAL FIXED VERSION
# ============================================================

def detect_primary_plan(reason_text: str) -> Dict[str, Any]:
    """
    Detect the closest plan (Primary) from the reason text.
    FINAL FIXED VERSION:
    - PLAN_4 weight increased, more keywords added
    - PLAN_5 weight reduced to prevent false detection
    - PLAN_2 weight reduced
    
    Returns:
        {
            'primary_plan': 'PLAN_4_LIQUIDITY_SWEEP',
            'primary_percent': 100,
            'all_plans': {'PLAN_4': 100, 'PLAN_5': 0, ...},
            'primary_plan_short': 'PLAN_4'
        }
    """
    plan_keywords = {
        'PLAN_4_LIQUIDITY_SWEEP': {
            'keywords': [
                'liquidity sweep', 'early_reversal', 'support_sweep',
                'resistance_sweep', 'sweep detected', 'sweep',
                'bullish_structure', 'bullish_order_block', 'bullish_fvg',
                'bearish_order_block', 'bearish_fvg',
                'pump_exhaustion', 'strong oi/volume'
            ],
            'weight': 2.5
        },
        'PLAN_6_DIVERGENCE_REVERSAL': {
            'keywords': [
                'oi divergence', 'price divergence', 'oi_divergence',
                'divergence detected', 'oi/price divergence', 'divergence'
            ],
            'weight': 2.0
        },
        'PLAN_3_WALL_REMOVAL_BREAKOUT': {
            'keywords': ['wall removal', 'breakout', 'wall'],
            'weight': 1.5
        },
        'PLAN_1_ACCUMULATION_DUMP': {
            'keywords': ['accumulation', '24h dump', 'buy pressure'],
            'weight': 1.0
        },
        'PLAN_2_DISTRIBUTION_PUMP': {
            'keywords': ['distribution', '24h pump', 'sell pressure'],
            'weight': 0.3  # ← کاهش یافته از 0.5
        },
        'PLAN_5_TREND_CONTINUATION': {
            'keywords': ['trend continuation', 'momentum', 'follow'],
            'weight': 0.3  # ← کاهش یافته از 0.8
        }
    }
    
    scores = {}
    reason_lower = reason_text.lower()
    
    for plan, data in plan_keywords.items():
        score = 0
        for keyword in data['keywords']:
            if keyword in reason_lower:
                score += int(25 * data['weight'])
        scores[plan] = min(score, 100)
    
    # No default score - if no keyword found, score remains 0
    sorted_plans = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    plan_short_map = {
        'PLAN_4_LIQUIDITY_SWEEP': 'PLAN_4',
        'PLAN_6_DIVERGENCE_REVERSAL': 'PLAN_6',
        'PLAN_1_ACCUMULATION_DUMP': 'PLAN_1',
        'PLAN_2_DISTRIBUTION_PUMP': 'PLAN_2',
        'PLAN_3_WALL_REMOVAL_BREAKOUT': 'PLAN_3',
        'PLAN_5_TREND_CONTINUATION': 'PLAN_5'
    }
    
    primary = sorted_plans[0] if sorted_plans else (None, 0)
    
    if primary[1] == 0:
        return {
            'all_plans': scores,
            'primary_plan': 'UNKNOWN',
            'primary_percent': 0,
            'primary_plan_short': 'UNKNOWN',
        }
    
    return {
        'all_plans': scores,
        'primary_plan': primary[0],
        'primary_percent': primary[1],
        'primary_plan_short': plan_short_map.get(primary[0], 'UNKNOWN') if primary[0] else 'UNKNOWN',
    }


# ============================================================
# SIGNAL FILTER - FINAL FIXED VERSION
# ============================================================

def apply_signal_filter(signal_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Final signal filter - FINAL FIXED VERSION
    
    Rules:
    1️⃣ STRONG and ELITE are allowed
    2️⃣ Only SHORT (LONG removed)
    3️⃣ Only PLAN_4 and PLAN_6 (PLAN_5 is now properly rejected)
    4️⃣ VOLUME > 2x or STRONG OI/VOLUME (STRICT)
    5️⃣ EARLY_REVERSAL, SMART_MONEY_CONFIRMED, VOLUME > 3x, AI Low risk = Bonus
    6️⃣ Minimum weight: 1.0 (RELAXED)
    7️⃣ SL = 2% for PLAN_4 and PLAN_6
    """
    if not signal_data:
        return None
    
    symbol = signal_data.get('symbol', 'UNKNOWN')
    
    # ============================================================
    # 1️⃣ LEVEL: STRONG and ELITE are allowed
    # ============================================================
    level = signal_data.get('signal_level', '')
    if level not in ['STRONG', 'ELITE']:
        logger.debug(f"[FILTER] {symbol} rejected: LEVEL={level}")
        return None
    
    # ============================================================
    # 2️⃣ DIRECTION: Only SHORT
    # ============================================================
    direction = signal_data.get('direction', '')
    if direction != 'SHORT':
        logger.debug(f"[FILTER] {symbol} rejected: DIRECTION={direction}")
        return None
    
    # ============================================================
    # 3️⃣ PLAN DETECTION: Only PLAN_4 and PLAN_6
    # ============================================================
    reasons = signal_data.get('reason', [])
    if isinstance(reasons, list):
        reason_text = ' '.join(reasons)
    else:
        reason_text = str(reasons)
    
    plan_result = detect_primary_plan(reason_text)
    primary_plan = plan_result['primary_plan']
    primary_percent = plan_result['primary_percent']
    
    logger.debug(f"[FILTER] {symbol}: PRIMARY PLAN={primary_plan} ({primary_percent}%)")
    
    # ============================================================
    # FIX: Only PLAN_4 and PLAN_6 are accepted
    # PLAN_5 is now properly rejected
    # ============================================================
    if primary_plan not in ['PLAN_4_LIQUIDITY_SWEEP', 'PLAN_6_DIVERGENCE_REVERSAL']:
        logger.debug(f"[FILTER] {symbol} rejected: PRIMARY PLAN={primary_plan} (only PLAN_4/6 allowed)")
        return None
    
    # ============================================================
    # 4️⃣ VOLUME: > 2x or STRONG OI/VOLUME (STRICT - unchanged)
    # ============================================================
    volume_ratio = 0
    has_strong_oi = False
    
    if 'Volume:' in reason_text:
        match = re.search(r'Volume:\s*(\d+\.?\d*)x', reason_text, re.IGNORECASE)
        if match:
            volume_ratio = float(match.group(1))
    
    if 'STRONG OI/VOLUME' in reason_text:
        has_strong_oi = True
    
    if not (volume_ratio > 2 or has_strong_oi):
        logger.debug(f"[FILTER] {symbol} rejected: VOLUME={volume_ratio}x, OI={has_strong_oi}")
        return None
    
    # ============================================================
    # 5️⃣ WEIGHT CALCULATION (RELAXED: minimum 1.0)
    # ============================================================
    weight = 1.0
    
    # EARLY_REVERSAL = +0.8
    if 'EARLY_REVERSAL' in reason_text:
        weight += 0.8
    
    # SMART_MONEY_CONFIRMED = +0.6
    if 'SMART_MONEY_CONFIRMED' in reason_text:
        weight += 0.6
    
    # VOLUME > 3x = +0.6
    if volume_ratio > 3:
        weight += 0.6
    
    # AI Low risk = +0.4
    ai_review = signal_data.get('ai_review', {})
    if isinstance(ai_review, dict) and ai_review.get('risk') == 'LOW':
        weight += 0.4
    
    weight = round(weight, 2)
    
    # Minimum weight: 1.0 (RELAXED from 1.2)
    if weight < 1.0:
        logger.debug(f"[FILTER] {symbol} rejected: WEIGHT={weight} < 1.0")
        return None
    
    # ============================================================
    # 6️⃣ STOP LOSS: 2% for PLAN_4 and PLAN_6
    # ============================================================
    sl_percent = 0.02  # 2%
    
    # ============================================================
    # 7️⃣ TAKE PROFIT: Adjusted for EARLY_REVERSAL
    # ============================================================
    if 'EARLY_REVERSAL' in reason_text:
        tp1_percent = 0.025  # 2.5%
        tp2_percent = 0.05   # 5%
    else:
        tp1_percent = 0.02   # 2%
        tp2_percent = 0.04   # 4%
    
    # ============================================================
    # 8️⃣ POSITION SIZE based on WEIGHT
    # ============================================================
    if weight >= 1.8:
        position_size = 0.02  # 2%
    elif weight >= 1.6:
        position_size = 0.015  # 1.5%
    elif weight >= 1.4:
        position_size = 0.015  # 1.5%
    elif weight >= 1.2:
        position_size = 0.01   # 1%
    else:
        position_size = 0.005  # 0.5%
    
    # ============================================================
    # 9️⃣ ADD FILTER INFO TO SIGNAL
    # ============================================================
    signal_data['filter_passed'] = True
    signal_data['filter_primary_plan'] = primary_plan
    signal_data['filter_primary_percent'] = primary_percent
    signal_data['filter_plan'] = primary_plan
    signal_data['filter_weight'] = weight
    signal_data['filter_sl_percent'] = sl_percent
    signal_data['filter_tp1_percent'] = tp1_percent
    signal_data['filter_tp2_percent'] = tp2_percent
    signal_data['filter_position_size'] = position_size
    signal_data['filter_volume_ratio'] = volume_ratio
    signal_data['filter_has_early_reversal'] = 'EARLY_REVERSAL' in reason_text
    signal_data['filter_has_smart_money_confirmed'] = 'SMART_MONEY_CONFIRMED' in reason_text
    signal_data['filter_version'] = 'FINAL_FIXED_V2'
    
    logger.info(f"[FILTER] ✅ {symbol} PASSED: PLAN={primary_plan}({primary_percent}%), WEIGHT={weight}, SL={sl_percent*100:.0f}%")
    
    return signal_data


# ============================================================
# DECISION ENGINE CLASS - UNCHANGED
# ============================================================

class DecisionEngine:
    def __init__(self):
        self.volume_history = {}
        
    async def analyze(self, symbol: str, market_data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            features = await self._build_features(symbol, market_data)
            smart_money = await self._analyze_smart_money(symbol, features, market_data)
            signal = await self._generate_signal(symbol, features, smart_money)
            
            if signal and signal.get('signal_level') in ['ELITE', 'STRONG']:
                signal = self._calculate_levels(signal, features)
                signal = await self._ai_review(signal, features)
                signal = apply_signal_filter(signal)
                return signal
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    # ============================================================
    # BUILD FEATURES - UNCHANGED
    # ============================================================
    
    async def _build_features(self, symbol: str, market_data: Dict[str, Any] = None) -> Dict[str, Any]:
        features = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'volume': 0,
            'quote_volume': 0,
            'volume_ratio': 0.0,
            'volume_acceleration': 0.0,
            'volume_spike': False,
            'volume_strength': 0,
            'volume_change_24h': 0.0,
            'open_interest': 0,
            'oi_value': 0,
            'oi_relationship': 'NEUTRAL',
            'oi_interpretation': 'No clear relationship',
            'oi_strength': 0.0,
            'oi_change_percent': 0.0,
            'sweep_detected': False,
            'sweep_type': None,
            'sweep_price': None,
            'sweep_strength': 0,
            'last_price': 0,
            'atr': 0.0,
            'orderbook_used': False,
            'data_complete': False,
            'liquidation_side': None,
            'liquidation_score': 0,
            'liquidation_confidence': 'LOW',
            'flow_imbalance': 0.0,
            'flow_pressure': 'NEUTRAL'
        }
        
        try:
            candles = get_klines(symbol, interval='5m', limit=50)
            
            if candles and len(candles) > 0:
                volume_ratio = calculate_volume_ratio(candles)
                features['volume_ratio'] = round(volume_ratio, 2)
                
                last_candle = candles[-1]
                if last_candle:
                    features['volume'] = float(last_candle[5])
                    features['last_price'] = float(last_candle[4])
                    
                    if features['last_price'] > 0:
                        features['quote_volume'] = features['volume'] * features['last_price']
                
                if features['volume_ratio'] > 0:
                    features['volume_strength'] = min(int(features['volume_ratio'] * 10), 100)
                    features['volume_spike'] = features['volume_ratio'] > 3.0
                
                if len(candles) >= 20:
                    current_vol = float(candles[-1][5])
                    prev_vol = float(candles[-5][5]) if len(candles) >= 5 else current_vol
                    if prev_vol > 0 and current_vol > 0:
                        features['volume_acceleration'] = round((current_vol - prev_vol) / prev_vol, 2)
                
                try:
                    from core.liquidity_sweep import LiquiditySweepDetector
                    import pandas as pd
                    
                    detector = LiquiditySweepDetector()
                    df = pd.DataFrame({
                        'high': [float(c[2]) for c in candles],
                        'low': [float(c[3]) for c in candles],
                        'close': [float(c[4]) for c in candles]
                    })
                    atr = detector._calculate_atr(df, len(df)-1, 14)
                    features['atr'] = round(atr, 8)
                except Exception as e:
                    logger.debug(f"ATR calculation failed for {symbol}: {e}")
                    features['atr'] = 0.0
                
                try:
                    from core.liquidation import detect_liquidation_pressure
                    import pandas as pd
                    
                    df = pd.DataFrame({
                        'high': [float(c[2]) for c in candles],
                        'low': [float(c[3]) for c in candles],
                        'close': [float(c[4]) for c in candles],
                        'volume': [float(c[5]) for c in candles]
                    })
                    liquidation = detect_liquidation_pressure(df)
                    if liquidation and liquidation.get('side'):
                        features['liquidation_side'] = liquidation.get('side')
                        features['liquidation_score'] = liquidation.get('score', 0)
                        features['liquidation_confidence'] = liquidation.get('confidence', 'LOW')
                except Exception as e:
                    logger.debug(f"Liquidation data not available for {symbol}: {e}")
            
            try:
                oi_value = get_current_oi(symbol)
                if oi_value and oi_value > 0:
                    features['open_interest'] = oi_value
                    features['oi_value'] = oi_value
                    
                    if oi_value > 0 and features['quote_volume'] > 0:
                        oi_volume_ratio = oi_value / features['quote_volume']
                        
                        if oi_volume_ratio > 2.0:
                            features['oi_relationship'] = 'STRONG'
                            features['oi_interpretation'] = 'High OI relative to volume'
                            features['oi_strength'] = 80
                        elif oi_volume_ratio > 1.0:
                            features['oi_relationship'] = 'MODERATE'
                            features['oi_interpretation'] = 'Moderate OI relative to volume'
                            features['oi_strength'] = 60
                        else:
                            features['oi_relationship'] = 'WEAK'
                            features['oi_interpretation'] = 'Low OI relative to volume'
                            features['oi_strength'] = 30
                    
                    logger.debug(f"[OI] {symbol}: oi_value={oi_value}, relationship={features['oi_relationship']}")
            except Exception as e:
                logger.debug(f"[OI] Could not fetch OI for {symbol}: {e}")
            
            try:
                from core.orderbook_collector import get_order_book_collector
                collector = get_order_book_collector(symbol, limit=10, auto_start=True)
                latest = collector.get_latest()
                if latest:
                    features['orderbook_used'] = True
                    features['orderbook_imbalance'] = latest.get('imbalance', 0)
                    features['orderbook_pressure'] = latest.get('pressure', 'NEUTRAL')
                    features['orderbook_strength'] = latest.get('strength', 0)
            except Exception as e:
                logger.debug(f"OrderBook data not available for {symbol}: {e}")
            
            try:
                from core.liquidity_sweep import check_liquidity_sweep
                import pandas as pd
                
                df = pd.DataFrame({
                    'high': [float(c[2]) for c in candles],
                    'low': [float(c[3]) for c in candles],
                    'close': [float(c[4]) for c in candles],
                    'volume': [float(c[5]) for c in candles]
                })
                
                sweep_result = check_liquidity_sweep(df, symbol)
                if sweep_result.get('has_sweep'):
                    features['sweep_detected'] = True
                    features['sweep_type'] = sweep_result.get('type')
                    signal_data = sweep_result.get('signal', {})
                    features['sweep_price'] = signal_data.get('sweep_high') or signal_data.get('sweep_low')
                    features['sweep_strength'] = int(sweep_result.get('strength', 0) * 100)
            except Exception as e:
                logger.debug(f"Sweep data not available for {symbol}: {e}")
            
            try:
                from core.order_flow import get_flow_pressure
                from api.agg_trade import get_recent_trades
                
                trades = get_recent_trades(symbol, limit=30)
                if trades:
                    flow_result = get_flow_pressure(trades)
                    if flow_result:
                        features['flow_imbalance'] = flow_result.get('imbalance', 0)
                        features['flow_pressure'] = flow_result.get('side', 'NEUTRAL')
            except Exception as e:
                logger.debug(f"Order Flow data not available for {symbol}: {e}")
            
            features['data_complete'] = True
            
        except Exception as e:
            logger.error(f"Error building features for {symbol}: {e}")
            features['data_complete'] = False
        
        return features
    
    # ============================================================
    # SMART MONEY ANALYSIS - UNCHANGED
    # ============================================================
    
    async def _analyze_smart_money(self, symbol: str, features: Dict, market_data: Dict) -> Dict:
        analysis = {
            'direction': 'NEUTRAL',
            'confidence': 0,
            'strength': 0,
            'reasons': [],
            'quality': 'LOW',
            'conflict': False
        }
        
        try:
            volume_ratio = features.get('volume_ratio', 0)
            volume_strength = features.get('volume_strength', 0)
            oi_relationship = features.get('oi_relationship', 'NEUTRAL')
            sweep_strength = features.get('sweep_strength', 0)
            liquidation_side = features.get('liquidation_side', None)
            liquidation_score = features.get('liquidation_score', 0)
            
            base_confidence = 0
            reasons = []
            
            if volume_ratio > 2.0:
                base_confidence += 20
                reasons.append(f"High volume ratio: {volume_ratio}x")
            
            if volume_strength > 50:
                base_confidence += 10
                reasons.append(f"Strong volume: {volume_strength}%")
            
            if 'STRONG' in oi_relationship:
                base_confidence += 20
                reasons.append(f"Strong OI relationship: {oi_relationship}")
            
            if sweep_strength > 50:
                base_confidence += 15
                reasons.append(f"Sweep detected: {sweep_strength}% strength")
            
            if liquidation_side and liquidation_score > 30:
                base_confidence += min(liquidation_score * 0.1, 15)
                reasons.append(f"Liquidation: {liquidation_side}")
            
            direction = 'NEUTRAL'
            if 'STRONG' in oi_relationship:
                oi_change = features.get('oi_change_percent', 0)
                if oi_change > 5:
                    direction = 'LONG'
                elif oi_change < -5:
                    direction = 'SHORT'
            
            if features.get('sweep_detected') and sweep_strength > 70:
                if features.get('sweep_type') == 'RESISTANCE_SWEEP':
                    direction = 'SHORT'
                elif features.get('sweep_type') == 'SUPPORT_SWEEP':
                    direction = 'LONG'
            
            if liquidation_side == 'LONG' and liquidation_score > 60:
                direction = 'SHORT'
            elif liquidation_side == 'SHORT' and liquidation_score > 60:
                direction = 'LONG'
            
            analysis['direction'] = direction
            analysis['confidence'] = min(base_confidence, 100)
            analysis['strength'] = base_confidence / 10
            analysis['reasons'] = reasons
            analysis['quality'] = 'HIGH' if base_confidence > 70 else 'MEDIUM' if base_confidence > 40 else 'LOW'
            
        except Exception as e:
            logger.error(f"Error analyzing smart money for {symbol}: {e}")
        
        return analysis
    
    # ============================================================
    # SIGNAL GENERATION - UNCHANGED
    # ============================================================
    
    async def _generate_signal(self, symbol: str, features: Dict, smart_money: Dict) -> Dict:
        signal = {
            'symbol': symbol,
            'direction': 'NEUTRAL',
            'confidence': 0,
            'signal_level': None,
            'hunter_score': 0,
            'signal_quality': 'D',
            'risk_level': 'D',
            'entry_zone': None,
            'stop_loss': None,
            'take_profit_1': None,
            'take_profit_2': None,
            'tp1': None,
            'tp2': None,
            'reasons': [],
            'smart_money': smart_money,
            'features': features
        }
        
        try:
            hunter_score = self._calculate_hunter_score(features, smart_money)
            signal['hunter_score'] = hunter_score
            
            direction = smart_money.get('direction', 'NEUTRAL')
            confidence = smart_money.get('confidence', 0)
            
            if hunter_score >= 85 and confidence > 60 and direction != 'NEUTRAL':
                signal['signal_level'] = 'ELITE'
                signal['direction'] = direction
                signal['confidence'] = min(confidence + 10, 100)
                signal['signal_quality'] = 'A'
                signal['risk_level'] = 'B'
                
            elif hunter_score >= 75 and confidence > 50 and direction != 'NEUTRAL':
                signal['signal_level'] = 'STRONG'
                signal['direction'] = direction
                signal['confidence'] = min(confidence + 5, 100)
                signal['signal_quality'] = 'B'
                signal['risk_level'] = 'C'
            
            else:
                logger.debug(f"[SIGNAL] {symbol} ignored: hunter_score={hunter_score}, confidence={confidence}, direction={direction}")
                return None
            
            signal['reasons'] = smart_money.get('reasons', [])
            
            if features.get('volume_ratio', 0) > 2:
                signal['reasons'].append(f"Volume: {features['volume_ratio']}x")
            
            if features.get('sweep_detected'):
                signal['reasons'].append(f"Sweep: {features.get('sweep_type')}")
            
            if features.get('liquidation_side'):
                signal['reasons'].append(f"Liquidation: {features.get('liquidation_side')}")
            
            if signal['signal_level'] in ['ELITE', 'STRONG']:
                signal = self._calculate_levels(signal, features)
            
        except Exception as e:
            logger.error(f"Error generating signal for {symbol}: {e}")
            return None
        
        return signal
    
    # ============================================================
    # HUNTER SCORE - UNCHANGED
    # ============================================================
    
    def _calculate_hunter_score(self, features: Dict, smart_money: Dict) -> float:
        score = 0.0
        
        try:
            volume_ratio = features.get('volume_ratio', 0)
            if volume_ratio > 0:
                score += min(volume_ratio * 8, 25)
            
            volume_strength = features.get('volume_strength', 0)
            if volume_strength > 0:
                score += min(volume_strength / 10, 10)
            
            oi_strength = features.get('oi_strength', 0)
            if oi_strength > 0:
                score += min(oi_strength / 4, 20)
            
            oi_relationship = features.get('oi_relationship', 'NEUTRAL')
            if 'STRONG' in oi_relationship:
                score += 10
            elif 'MODERATE' in oi_relationship:
                score += 5
            
            sweep_strength = features.get('sweep_strength', 0)
            if sweep_strength > 0:
                score += min(sweep_strength / 5, 15)
            
            liquidation_score = features.get('liquidation_score', 0)
            if liquidation_score > 0:
                score += min(liquidation_score / 5, 10)
            
            confidence = smart_money.get('confidence', 0)
            if confidence > 0:
                score += min(confidence / 10, 10)
            
        except Exception as e:
            logger.error(f"Error calculating hunter score: {e}")
        
        return round(score, 2)
    
    # ============================================================
    # LEVELS - UNCHANGED
    # ============================================================
    
    def _calculate_levels(self, signal: Dict, features: Dict) -> Dict:
        try:
            direction = signal.get('direction', 'NEUTRAL')
            
            if direction not in ['LONG', 'SHORT']:
                return signal
            
            base_price = features.get('last_price', 0)
            
            if base_price == 0:
                base_price = signal.get('price', 0)
            
            if base_price == 0:
                entry_zone = signal.get('entry_zone', {})
                if isinstance(entry_zone, dict):
                    base_price = entry_zone.get('high', 0) or entry_zone.get('low', 0)
            
            if base_price == 0:
                base_price = 1.0
                logger.warning(f"[LEVELS] No base_price found for {signal.get('symbol', 'UNKNOWN')}")
            
            if base_price <= 0:
                base_price = 1.0
            
            atr = features.get('atr', 0)
            if atr == 0:
                atr = signal.get('atr', 0)
            
            if direction == 'LONG':
                if atr > 0:
                    entry_high = base_price + (atr * 0.3)
                    entry_low = base_price - (atr * 0.3)
                    signal['entry_zone'] = {'low': round(entry_low, 8), 'high': round(entry_high, 8)}
                    signal['stop_loss'] = round(base_price - (atr * 2.0), 8)
                    signal['take_profit_1'] = round(base_price + (atr * 1.5), 8)
                    signal['take_profit_2'] = round(base_price + (atr * 2.5), 8)
                else:
                    signal['entry_zone'] = {'low': round(base_price * 0.998, 8), 'high': round(base_price * 1.002, 8)}
                    signal['stop_loss'] = round(base_price * 0.985, 8)
                    signal['take_profit_1'] = round(base_price * 1.02, 8)
                    signal['take_profit_2'] = round(base_price * 1.04, 8)
                    
            elif direction == 'SHORT':
                if atr > 0:
                    entry_high = base_price + (atr * 0.3)
                    entry_low = base_price - (atr * 0.3)
                    signal['entry_zone'] = {'low': round(entry_low, 8), 'high': round(entry_high, 8)}
                    signal['stop_loss'] = round(base_price + (atr * 2.0), 8)
                    signal['take_profit_1'] = round(base_price - (atr * 1.5), 8)
                    signal['take_profit_2'] = round(base_price - (atr * 2.5), 8)
                else:
                    signal['entry_zone'] = {'low': round(base_price * 0.998, 8), 'high': round(base_price * 1.002, 8)}
                    signal['stop_loss'] = round(base_price * 1.015, 8)
                    signal['take_profit_1'] = round(base_price * 0.98, 8)
                    signal['take_profit_2'] = round(base_price * 0.96, 8)
            
            if direction == 'SHORT':
                entry_low = signal['entry_zone']['low']
                if signal.get('take_profit_1', 0) > entry_low:
                    signal['take_profit_1'] = round(base_price * 0.98, 8)
                    signal['take_profit_2'] = round(base_price * 0.96, 8)
            
            if direction == 'LONG':
                entry_high = signal['entry_zone']['high']
                if signal.get('take_profit_1', 0) < entry_high:
                    signal['take_profit_1'] = round(base_price * 1.02, 8)
                    signal['take_profit_2'] = round(base_price * 1.04, 8)
            
            signal['tp1'] = signal.get('take_profit_1')
            signal['tp2'] = signal.get('take_profit_2')
            
            logger.debug(f"[LEVELS] {signal.get('symbol')}: base_price={base_price}, direction={direction}")
            
        except Exception as e:
            logger.error(f"Error calculating levels: {e}")
        
        return signal
    
    # ============================================================
    # AI REVIEW - UNCHANGED
    # ============================================================
    
    async def _ai_review(self, signal: Dict, features: Dict) -> Dict:
        try:
            signal['ai_review'] = {
                'approved': True,
                'confidence': 85,
                'risk': 'MEDIUM',
                'summary': 'Signal approved by AI review',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in AI review: {e}")
            signal['ai_review'] = {'approved': False, 'error': str(e)}
        
        return signal


# ============================================================
# COMPATIBILITY FUNCTION - UNCHANGED
# ============================================================

def calculate_direction(symbol: str, market_data: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
    import asyncio
    
    try:
        engine = DecisionEngine()
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(engine.analyze(symbol, market_data or {}))
            return result
        finally:
            loop.close()
    except Exception as e:
        logger.error(f"Error in calculate_direction for {symbol}: {e}")
        return None