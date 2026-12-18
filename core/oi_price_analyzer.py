"""
Module: core/oi_price_analyzer.py
Purpose: OI/Price Relationship Analysis
Phase 3 - Feature Research

Analyzes the relationship between Open Interest and Price
to detect smart money activity.

Key Metrics:
- OI/Price Correlation
- OI Divergence Detection
- Smart Money Entry/Exit Signals
- OI Momentum
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class OIPriceAnalyzer:
    """
    OI/Price Relationship Analysis Engine
    """
    
    def __init__(self):
        self.history = {}
        
    def analyze_relationship(
        self,
        oi_values: List[float],
        price_values: List[float],
        periods: int = 10
    ) -> Dict[str, Any]:
        """
        Analyze OI/Price relationship
        
        Args:
            oi_values: List of OI values (most recent first)
            price_values: List of price values (most recent first)
            periods: Lookback period
            
        Returns:
            OI/Price relationship analysis
        """
        result = {
            'relationship': 'NEUTRAL',
            'correlation': 0.0,
            'oi_momentum': 0.0,
            'price_momentum': 0.0,
            'divergence': False,
            'divergence_type': 'NONE',
            'signal': 'NEUTRAL',
            'strength': 0.0,
            'interpretation': 'No clear relationship'
        }
        
        if not oi_values or not price_values or len(oi_values) < 2 or len(price_values) < 2:
            return result
        
        try:
            # Get recent values
            oi_recent = oi_values[:periods]
            price_recent = price_values[:periods]
            
            oi_older = oi_values[periods:periods * 2] if len(oi_values) >= periods * 2 else oi_values[1:periods + 1]
            price_older = price_values[periods:periods * 2] if len(price_values) >= periods * 2 else price_values[1:periods + 1]
            
            # Calculate averages
            avg_oi_recent = sum(oi_recent) / len(oi_recent) if oi_recent else 0
            avg_price_recent = sum(price_recent) / len(price_recent) if price_recent else 0
            
            avg_oi_older = sum(oi_older) / len(oi_older) if oi_older else 0
            avg_price_older = sum(price_older) / len(price_older) if price_older else 0
            
            # Calculate changes
            oi_change = (avg_oi_recent - avg_oi_older) / avg_oi_older if avg_oi_older > 0 else 0
            price_change = (avg_price_recent - avg_price_older) / avg_price_older if avg_price_older > 0 else 0
            
            result['oi_momentum'] = round(oi_change, 4)
            result['price_momentum'] = round(price_change, 4)
            
            # Calculate correlation (simplified)
            if len(oi_recent) >= 3 and len(price_recent) >= 3:
                # Compare directions
                oi_direction = 1 if oi_recent[0] > oi_recent[-1] else -1 if oi_recent[0] < oi_recent[-1] else 0
                price_direction = 1 if price_recent[0] > price_recent[-1] else -1 if price_recent[0] < price_recent[-1] else 0
                
                if oi_direction == price_direction:
                    result['correlation'] = 0.8 if oi_direction != 0 else 0
                    result['relationship'] = 'CONVERGENT'
                elif oi_direction != 0 and price_direction != 0:
                    result['correlation'] = -0.8
                    result['relationship'] = 'DIVERGENT'
                    result['divergence'] = True
                else:
                    result['correlation'] = 0
                    result['relationship'] = 'NEUTRAL'
            
            # Detect divergence types
            if result['divergence']:
                if oi_change > 0 and price_change < 0:
                    result['divergence_type'] = 'BULLISH_DIVERGENCE'
                    result['signal'] = 'BULLISH'
                    result['interpretation'] = 'OI increasing while price decreasing - smart money accumulation'
                    result['strength'] = min(100, abs(oi_change - price_change) * 50)
                elif oi_change < 0 and price_change > 0:
                    result['divergence_type'] = 'BEARISH_DIVERGENCE'
                    result['signal'] = 'BEARISH'
                    result['interpretation'] = 'OI decreasing while price increasing - smart money distribution'
                    result['strength'] = min(100, abs(oi_change - price_change) * 50)
            
            # Determine relationship
            if not result['divergence']:
                if oi_change > 0.05 and price_change > 0.05:
                    result['relationship'] = 'STRONG_BULLISH'
                    result['interpretation'] = 'Both OI and price increasing - strong uptrend'
                    result['signal'] = 'BULLISH'
                    result['strength'] = min(100, (oi_change + price_change) * 50)
                elif oi_change < -0.05 and price_change < -0.05:
                    result['relationship'] = 'STRONG_BEARISH'
                    result['interpretation'] = 'Both OI and price decreasing - strong downtrend'
                    result['signal'] = 'BEARISH'
                    result['strength'] = min(100, abs(oi_change + price_change) * 50)
                elif oi_change > 0.05 and abs(price_change) < 0.02:
                    result['relationship'] = 'OI_ACCUMULATION'
                    result['interpretation'] = 'OI increasing while price stable - accumulation'
                    result['signal'] = 'BULLISH'
                    result['strength'] = min(100, oi_change * 50)
                elif oi_change < -0.05 and abs(price_change) < 0.02:
                    result['relationship'] = 'OI_DISTRIBUTION'
                    result['interpretation'] = 'OI decreasing while price stable - distribution'
                    result['signal'] = 'BEARISH'
                    result['strength'] = min(100, abs(oi_change) * 50)
            
        except Exception as e:
            logger.error(f"Error analyzing OI/Price relationship: {e}")
            
        return result
    
    def analyze_symbol(
        self,
        symbol: str,
        oi_data: Dict[str, Any],
        price_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze OI/Price relationship for a symbol
        
        Args:
            symbol: Trading symbol
            oi_data: OI data from API
            price_data: Price data from API
            
        Returns:
            OI/Price relationship analysis
        """
        result = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'relationship': 'NEUTRAL',
            'correlation': 0.0,
            'oi_momentum': 0.0,
            'price_momentum': 0.0,
            'divergence': False,
            'divergence_type': 'NONE',
            'signal': 'NEUTRAL',
            'strength': 0.0,
            'interpretation': 'No clear relationship',
            'score': 0.0
        }
        
        try:
            # Extract data
            oi_values = oi_data.get('oi_values', [])
            price_values = price_data.get('price_values', [])
            
            current_oi = oi_data.get('current_oi', 0)
            current_price = price_data.get('current_price', 0)
            
            if not oi_values and current_oi > 0:
                oi_values = [current_oi]
            
            if not price_values and current_price > 0:
                price_values = [current_price]
            
            # Analyze relationship
            analysis = self.analyze_relationship(oi_values, price_values)
            
            result['relationship'] = analysis.get('relationship', 'NEUTRAL')
            result['correlation'] = analysis.get('correlation', 0)
            result['oi_momentum'] = analysis.get('oi_momentum', 0)
            result['price_momentum'] = analysis.get('price_momentum', 0)
            result['divergence'] = analysis.get('divergence', False)
            result['divergence_type'] = analysis.get('divergence_type', 'NONE')
            result['signal'] = analysis.get('signal', 'NEUTRAL')
            result['strength'] = analysis.get('strength', 0)
            result['interpretation'] = analysis.get('interpretation', 'No clear relationship')
            
            # Calculate score
            score = 0.0
            if result['signal'] == 'BULLISH':
                score += result['strength'] * 0.5
            elif result['signal'] == 'BEARISH':
                score += result['strength'] * 0.5
            
            if result['divergence']:
                score += 20
            
            result['score'] = round(min(score, 100), 2)
            
        except Exception as e:
            logger.error(f"Error analyzing OI/Price for {symbol}: {e}")
            
        return result


# ============================================================
# STANDALONE FUNCTIONS FOR EASY INTEGRATION
# ============================================================

def analyze_oi_price_relationship(
    oi_values: List[float],
    price_values: List[float],
    periods: int = 10
) -> Dict[str, Any]:
    """
    Standalone function for OI/Price relationship analysis
    
    Args:
        oi_values: List of OI values (most recent first)
        price_values: List of price values (most recent first)
        periods: Lookback period
        
    Returns:
        OI/Price relationship analysis
    """
    analyzer = OIPriceAnalyzer()
    return analyzer.analyze_relationship(oi_values, price_values, periods)


def analyze_symbol_oi_price(
    symbol: str,
    oi_data: Dict[str, Any],
    price_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Standalone function for symbol OI/Price analysis
    
    Args:
        symbol: Trading symbol
        oi_data: OI data from API
        price_data: Price data from API
        
    Returns:
        OI/Price relationship analysis
    """
    analyzer = OIPriceAnalyzer()
    return analyzer.analyze_symbol(symbol, oi_data, price_data)