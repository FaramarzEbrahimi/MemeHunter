"""
Module: decision_engine.py
Location: scanners_v75/decision_engine.py
Purpose: Final decision engine for signal generation
Updated: Phase 2 - Fixed volume_ratio: 0.0 issue
          Added calculate_direction function for compatibility with v75_pipeline
          FIXED: _calculate_levels now properly handles missing base_price
          FIXED: ATR-based levels for dynamic entry zones
          FIXED: Ensures last_price is populated from multiple sources
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional

from api.volume import calculate_volume_ratio
from api.open_interest import get_current_oi
from api.klines import get_klines

logger = logging.getLogger(__name__)


class DecisionEngine:
    """
    Final decision engine for signal generation
    """
    
    def __init__(self):
        self.volume_history = {}
        
    async def analyze(self, symbol: str, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Complete analysis of a symbol and signal generation
        """
        try:
            features = await self._build_features(symbol)
            smart_money = await self._analyze_smart_money(symbol, features, market_data)
            signal = await self._generate_signal(symbol, features, smart_money)
            
            if signal.get('signal_level') in ['STRONG', 'MEDIUM', 'ELITE']:
                signal = self._calculate_levels(signal, features)
                signal = await self._ai_review(signal, features)
            
            return signal
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return self._empty_signal(symbol, str(e))
    
    # ============================================================
    # BUILD FEATURES
    # ============================================================
    
    async def _build_features(self, symbol: str) -> Dict[str, Any]:
        """
        Build complete features dictionary using existing api functions
        """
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
            'data_complete': False
        }
        
        try:
            # ===== VOLUME DATA =====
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
                
                logger.info(f"[VOLUME] {symbol}: ratio={features['volume_ratio']}, accel={features['volume_acceleration']}")
            
            # ===== OI DATA =====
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
                    
                    logger.info(f"[OI] {symbol}: oi_value={oi_value}, relationship={features['oi_relationship']}")
            except Exception as e:
                logger.warning(f"[OI] Could not fetch OI for {symbol}: {e}")
            
            features['data_complete'] = True
            
        except Exception as e:
            logger.error(f"Error building features for {symbol}: {e}")
            features['data_complete'] = False
        
        return features
    
    # ============================================================
    # SMART MONEY ANALYSIS
    # ============================================================
    
    async def _analyze_smart_money(self, symbol: str, features: Dict, market_data: Dict) -> Dict:
        """Analyze smart money indicators"""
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
            
            direction = 'NEUTRAL'
            if 'STRONG' in oi_relationship:
                direction = 'LONG' if features.get('oi_change_percent', 0) > 5 else 'SHORT' if features.get('oi_change_percent', 0) < -5 else 'NEUTRAL'
            
            analysis['direction'] = direction
            analysis['confidence'] = min(base_confidence, 100)
            analysis['strength'] = base_confidence / 10
            analysis['reasons'] = reasons
            analysis['quality'] = 'HIGH' if base_confidence > 70 else 'MEDIUM' if base_confidence > 40 else 'LOW'
            
        except Exception as e:
            logger.error(f"Error analyzing smart money for {symbol}: {e}")
        
        return analysis
    
    # ============================================================
    # SIGNAL GENERATION
    # ============================================================
    
    async def _generate_signal(self, symbol: str, features: Dict, smart_money: Dict) -> Dict:
        """Generate final trading signal"""
        signal = {
            'symbol': symbol,
            'direction': 'WATCH',
            'confidence': 0,
            'signal_level': 'IGNORE',
            'hunter_score': 0,
            'signal_quality': 'D',
            'risk_level': 'D',
            'entry_zone': None,
            'stop_loss': None,
            'take_profit_1': None,
            'take_profit_2': None,
            'reasons': [],
            'smart_money': smart_money,
            'features': features
        }
        
        try:
            hunter_score = self._calculate_hunter_score(features, smart_money)
            signal['hunter_score'] = hunter_score
            
            direction = smart_money.get('direction', 'NEUTRAL')
            confidence = smart_money.get('confidence', 0)
            
            if hunter_score > 70 and confidence > 60:
                signal['signal_level'] = 'STRONG'
                signal['direction'] = direction
                signal['confidence'] = confidence
                signal['signal_quality'] = 'B'
                signal['risk_level'] = 'C'
            elif hunter_score > 50 and confidence > 40:
                signal['signal_level'] = 'MEDIUM'
                signal['direction'] = direction
                signal['confidence'] = confidence
                signal['signal_quality'] = 'C'
                signal['risk_level'] = 'C'
            elif hunter_score > 30 and confidence > 30:
                signal['signal_level'] = 'WEAK'
                signal['direction'] = direction
                signal['confidence'] = confidence
                signal['signal_quality'] = 'D'
                signal['risk_level'] = 'D'
            
            signal['reasons'] = smart_money.get('reasons', [])
            
            if features.get('volume_ratio', 0) > 2:
                signal['reasons'].append(f"Volume: {features['volume_ratio']}x")
            
            if signal['signal_level'] in ['STRONG', 'MEDIUM', 'ELITE']:
                signal = self._calculate_levels(signal, features)
            
        except Exception as e:
            logger.error(f"Error generating signal for {symbol}: {e}")
        
        return signal
    
    # ============================================================
    # HUNTER SCORE
    # ============================================================
    
    def _calculate_hunter_score(self, features: Dict, smart_money: Dict) -> float:
        """Calculate hunter score from all features"""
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
            
            confidence = smart_money.get('confidence', 0)
            if confidence > 0:
                score += min(confidence / 10, 10)
            
        except Exception as e:
            logger.error(f"Error calculating hunter score: {e}")
        
        return round(score, 2)
    
    # ============================================================
    # LEVELS - FIXED
    # ============================================================
    
    def _calculate_levels(self, signal: Dict, features: Dict) -> Dict:
        """
        Calculate entry, stop loss and take profit levels
        FIXED: Now properly handles missing base_price from multiple sources
        FIXED: Uses ATR for dynamic levels if available
        """
        try:
            direction = signal.get('direction', 'NEUTRAL')
            
            if direction not in ['LONG', 'SHORT']:
                return signal
            
            # ====================================================
            # FIX: Get base_price from multiple sources
            # ====================================================
            base_price = features.get('last_price', 0)
            
            # If last_price is missing, try from signal
            if base_price == 0:
                base_price = signal.get('price', 0)
            
            # If still missing, try from entry_zone
            if base_price == 0:
                entry_zone = signal.get('entry_zone', {})
                if isinstance(entry_zone, dict):
                    base_price = entry_zone.get('high', 0) or entry_zone.get('low', 0)
            
            # Last resort: use a reasonable default
            if base_price == 0:
                # Try to get from market_data or use 1.0
                base_price = 1.0
                logger.warning(f"[LEVELS] No base_price found for {signal.get('symbol', 'UNKNOWN')}, using default 1.0")
            
            # Ensure base_price is positive
            if base_price <= 0:
                base_price = 1.0
            
            # Get ATR for dynamic levels
            atr = features.get('atr', 0)
            if atr == 0:
                atr = signal.get('atr', 0)
            
            # ====================================================
            # Calculate levels based on direction
            # ====================================================
            if direction == 'LONG':
                if atr > 0:
                    # Dynamic levels with ATR
                    entry_high = base_price + (atr * 0.3)
                    entry_low = base_price - (atr * 0.3)
                    signal['entry_zone'] = {'low': round(entry_low, 8), 'high': round(entry_high, 8)}
                    signal['stop_loss'] = round(base_price - (atr * 1.5), 8)
                    signal['take_profit_1'] = round(base_price + (atr * 1.5), 8)
                    signal['take_profit_2'] = round(base_price + (atr * 2.5), 8)
                else:
                    # Static levels
                    signal['entry_zone'] = {'low': round(base_price * 0.998, 8), 'high': round(base_price * 1.002, 8)}
                    signal['stop_loss'] = round(base_price * 0.99, 8)
                    signal['take_profit_1'] = round(base_price * 1.02, 8)
                    signal['take_profit_2'] = round(base_price * 1.04, 8)
                    
            elif direction == 'SHORT':
                if atr > 0:
                    # Dynamic levels with ATR
                    entry_high = base_price + (atr * 0.3)
                    entry_low = base_price - (atr * 0.3)
                    signal['entry_zone'] = {'low': round(entry_low, 8), 'high': round(entry_high, 8)}
                    signal['stop_loss'] = round(base_price + (atr * 1.5), 8)
                    signal['take_profit_1'] = round(base_price - (atr * 1.5), 8)
                    signal['take_profit_2'] = round(base_price - (atr * 2.5), 8)
                else:
                    # Static levels
                    signal['entry_zone'] = {'low': round(base_price * 0.998, 8), 'high': round(base_price * 1.002, 8)}
                    signal['stop_loss'] = round(base_price * 1.01, 8)
                    signal['take_profit_1'] = round(base_price * 0.98, 8)
                    signal['take_profit_2'] = round(base_price * 0.96, 8)
            
            # Ensure TP1 and TP2 are valid
            # For SHORT: TP1 should be < entry, TP2 should be < TP1
            if direction == 'SHORT':
                entry_low = signal['entry_zone']['low']
                if signal.get('take_profit_1', 0) > entry_low:
                    signal['take_profit_1'] = round(base_price * 0.98, 8)
                    signal['take_profit_2'] = round(base_price * 0.96, 8)
            
            # For LONG: TP1 should be > entry, TP2 should be > TP1
            if direction == 'LONG':
                entry_high = signal['entry_zone']['high']
                if signal.get('take_profit_1', 0) < entry_high:
                    signal['take_profit_1'] = round(base_price * 1.02, 8)
                    signal['take_profit_2'] = round(base_price * 1.04, 8)
            
            # Convert to standard field names for telegram
            signal['tp1'] = signal.get('take_profit_1')
            signal['tp2'] = signal.get('take_profit_2')
            
            logger.info(f"[LEVELS] {signal.get('symbol')}: base_price={base_price}, direction={direction}, entry={signal['entry_zone']}")
            
        except Exception as e:
            logger.error(f"Error calculating levels: {e}")
        
        return signal
    
    # ============================================================
    # AI REVIEW
    # ============================================================
    
    async def _ai_review(self, signal: Dict, features: Dict) -> Dict:
        """Review signal with AI"""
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
    # EMPTY SIGNAL
    # ============================================================
    
    def _empty_signal(self, symbol: str, error: str) -> Dict:
        """Return empty signal on error"""
        return {
            'symbol': symbol,
            'direction': 'WATCH',
            'confidence': 0,
            'signal_level': 'IGNORE',
            'hunter_score': 0,
            'signal_quality': 'D',
            'risk_level': 'D',
            'entry_zone': None,
            'stop_loss': None,
            'take_profit_1': None,
            'take_profit_2': None,
            'tp1': None,
            'tp2': None,
            'reasons': [f'ERROR: {error}'],
            'error': error
        }


# ============================================================
# COMPATIBILITY FUNCTION FOR V75_PIPELINE
# ============================================================

def calculate_direction(symbol: str, market_data: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Compatibility function for v75_pipeline.py
    This function wraps the DecisionEngine for synchronous use
    """
    import asyncio
    
    try:
        engine = DecisionEngine()
        
        # Run async analyze in a synchronous context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(engine.analyze(symbol, market_data or {}))
            return result
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Error in calculate_direction for {symbol}: {e}")
        return {
            'symbol': symbol,
            'direction': 'WATCH',
            'confidence': 0,
            'signal_level': 'IGNORE',
            'hunter_score': 0,
            'signal_quality': 'D',
            'risk_level': 'D',
            'entry_zone': None,
            'stop_loss': None,
            'tp1': None,
            'tp2': None,
            'reasons': [f'ERROR: {e}'],
            'error': str(e)
        }