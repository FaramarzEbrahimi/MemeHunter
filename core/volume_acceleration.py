"""
Module: core/volume_acceleration.py
Purpose: Volume Acceleration Analysis
Phase 3 - Feature Research

Volume Acceleration measures the rate of change in trading volume
to detect momentum shifts and potential breakouts.

Key Metrics:
- Volume Acceleration (rate of change)
- Volume Momentum (trend strength)
- Volume Spike Detection
- Volume Divergence with Price
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class VolumeAccelerationAnalyzer:
    """
    Volume Acceleration Analysis Engine
    """
    
    def __init__(self):
        self.history = {}
        
    def calculate_acceleration(
        self,
        volumes: List[float],
        periods: int = 10
    ) -> Dict[str, Any]:
        """
        Calculate volume acceleration metrics
        
        Args:
            volumes: List of volume values (most recent first)
            periods: Lookback period for calculation
            
        Returns:
            Dictionary with acceleration metrics
        """
        result = {
            'acceleration': 0.0,
            'momentum': 0.0,
            'spike_detected': False,
            'spike_magnitude': 0.0,
            'trend': 'NEUTRAL',
            'strength': 0.0,
            'divergence': 'NONE'
        }
        
        if not volumes or len(volumes) < periods + 1:
            return result
        
        try:
            # Get the most recent periods
            recent = volumes[:periods]
            older = volumes[periods:periods * 2] if len(volumes) >= periods * 2 else volumes[1:periods + 1]
            
            # Calculate averages
            avg_recent = sum(recent) / len(recent) if recent else 0
            avg_older = sum(older) / len(older) if older else 0
            
            # Calculate volume ratio (recent vs older)
            volume_ratio = avg_recent / avg_older if avg_older > 0 else 0
            
            # Calculate acceleration (rate of change)
            if len(recent) >= 3:
                current = recent[0]
                prev = recent[1]
                older_prev = recent[2]
                
                # Rate of change
                roc = (current - prev) / prev if prev > 0 else 0
                
                # Acceleration (change in rate of change)
                roc_prev = (prev - older_prev) / older_prev if older_prev > 0 else 0
                acceleration = roc - roc_prev if roc_prev != 0 else roc
                
                result['acceleration'] = round(acceleration, 4)
            
            # Calculate momentum (trend strength)
            momentum = sum([volumes[i] - volumes[i+1] for i in range(min(5, len(volumes) - 1))]) / 5
            result['momentum'] = round(momentum, 2)
            
            # Detect spikes (volume > 2x average)
            avg = avg_recent
            current_volume = volumes[0] if volumes else 0
            
            if avg > 0 and current_volume > avg * 2:
                result['spike_detected'] = True
                result['spike_magnitude'] = round(current_volume / avg, 2)
            
            # Determine trend
            if volume_ratio > 1.2:
                result['trend'] = 'INCREASING'
                result['strength'] = min(100, (volume_ratio - 1) * 50)
            elif volume_ratio < 0.8:
                result['trend'] = 'DECREASING'
                result['strength'] = min(100, (1 - volume_ratio) * 50)
            else:
                result['trend'] = 'NEUTRAL'
                result['strength'] = 50
            
            # Calculate divergence (price vs volume)
            result['divergence'] = self._detect_divergence(volumes)
            
        except Exception as e:
            logger.error(f"Error calculating volume acceleration: {e}")
            
        return result
    
    def _detect_divergence(self, volumes: List[float]) -> str:
        """
        Detect divergence between volume and price trends
        """
        # Simplified - returns NONE for now
        # Will be enhanced in Phase 4
        return 'NONE'
    
    def analyze_symbol(
        self,
        symbol: str,
        volume_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze volume acceleration for a symbol
        
        Args:
            symbol: Trading symbol
            volume_data: Volume data from API
            
        Returns:
            Volume acceleration analysis results
        """
        result = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'volume_acceleration': 0.0,
            'volume_momentum': 0.0,
            'spike_detected': False,
            'spike_magnitude': 0.0,
            'trend': 'NEUTRAL',
            'strength': 0.0,
            'score': 0.0,
            'signal': 'NEUTRAL'
        }
        
        try:
            # Extract volume data
            volumes = volume_data.get('volumes', [])
            current_volume = volume_data.get('current_volume', 0)
            avg_volume = volume_data.get('avg_volume', 0)
            
            if not volumes and current_volume > 0:
                volumes = [current_volume]
            
            # Calculate acceleration
            accel_result = self.calculate_acceleration(volumes)
            
            result['volume_acceleration'] = accel_result.get('acceleration', 0)
            result['volume_momentum'] = accel_result.get('momentum', 0)
            result['spike_detected'] = accel_result.get('spike_detected', False)
            result['spike_magnitude'] = accel_result.get('spike_magnitude', 0)
            result['trend'] = accel_result.get('trend', 'NEUTRAL')
            result['strength'] = accel_result.get('strength', 0)
            
            # Calculate score
            score = 0.0
            if result['trend'] == 'INCREASING':
                score += result['strength'] * 0.4
                result['signal'] = 'BULLISH'
            elif result['trend'] == 'DECREASING':
                score += result['strength'] * 0.4
                result['signal'] = 'BEARISH'
            
            if result['spike_detected']:
                score += min(result['spike_magnitude'] * 5, 20)
                result['signal'] = 'BULLISH' if result['signal'] == 'BULLISH' else 'WATCH'
            
            result['score'] = round(min(score, 100), 2)
            
        except Exception as e:
            logger.error(f"Error analyzing volume acceleration for {symbol}: {e}")
            
        return result


# ============================================================
# STANDALONE FUNCTION FOR EASY INTEGRATION
# ============================================================

def calculate_volume_acceleration(
    volumes: List[float],
    periods: int = 10
) -> Dict[str, Any]:
    """
    Standalone function for volume acceleration calculation
    
    Args:
        volumes: List of volume values (most recent first)
        periods: Lookback period
        
    Returns:
        Volume acceleration metrics
    """
    analyzer = VolumeAccelerationAnalyzer()
    return analyzer.calculate_acceleration(volumes, periods)


def analyze_symbol_volume_acceleration(
    symbol: str,
    volume_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Standalone function for symbol volume acceleration analysis
    
    Args:
        symbol: Trading symbol
        volume_data: Volume data from API
        
    Returns:
        Volume acceleration analysis
    """
    analyzer = VolumeAccelerationAnalyzer()
    return analyzer.analyze_symbol(symbol, volume_data)