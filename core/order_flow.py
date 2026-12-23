# ============================================================
# MEMEHUNTER V9
# ORDER FLOW ENGINE V1
#
# Analyze order flow using aggTrade data
# - Buy/Sell volume separation
# - Order flow pressure
# - Flow imbalance
# - Cumulative flow analysis
#
# Data source: Binance aggTrade WebSocket or REST
# ============================================================

import mini_pandas as pd
import mini_numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
import random

logger = logging.getLogger(__name__)


# ============================================================
# ORDER FLOW ANALYZER
# ============================================================

class OrderFlowAnalyzer:
    """
    Analyze order flow from trade data
    
    Features:
    - Separate buy and sell volumes
    - Calculate flow imbalance
    - Detect aggressive orders
    - Cumulative flow analysis
    - Flow pressure scoring
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {
            'lookback_bars': 20,
            'volume_threshold': 1.5,
            'imbalance_threshold': 0.3,
            'aggressive_threshold': 2.0,
        }
        self.logger = logging.getLogger(__name__)
    
    def analyze_trades(self, trades: List[Dict]) -> Dict:
        """
        Analyze order flow from trade list
        
        Args:
            trades: List of trade dicts with fields:
                - price: trade price
                - quantity: trade quantity
                - time: trade timestamp
                - is_buyer_maker: True if buyer is maker (sell order)
                
        Returns:
            Dict with flow analysis
        """
        result = {
            'buy_volume': 0.0,
            'sell_volume': 0.0,
            'total_volume': 0.0,
            'flow_imbalance': 0.0,
            'flow_pressure': 'NEUTRAL',
            'aggressive_buy_volume': 0.0,
            'aggressive_sell_volume': 0.0,
            'avg_trade_size': 0.0,
            'trade_count': 0,
            'pressure_score': 0,
            'confidence': 'LOW',
            'reasons': [],
            'timestamp': datetime.now().isoformat()
        }
        
        if not trades:
            result['reasons'].append('NO_TRADE_DATA')
            return result
        
        try:
            buy_volume = 0.0
            sell_volume = 0.0
            agg_buy = 0.0
            agg_sell = 0.0
            total_qty = 0.0
            count = 0
            
            # Calculate average trade size for aggressive detection
            for trade in trades:
                qty = float(trade.get('quantity', 0))
                total_qty += qty
                count += 1
                
                # is_buyer_maker = True means buyer is maker (sell order)
                # So this is a sell trade (taker is seller)
                if trade.get('is_buyer_maker', False):
                    sell_volume += qty
                else:
                    buy_volume += qty
            
            avg_qty = total_qty / count if count > 0 else 0
            
            result['buy_volume'] = round(buy_volume, 4)
            result['sell_volume'] = round(sell_volume, 4)
            result['total_volume'] = round(total_qty, 4)
            result['avg_trade_size'] = round(avg_qty, 4)
            result['trade_count'] = count
            
            # Calculate imbalance
            total = buy_volume + sell_volume
            if total > 0:
                imbalance = (buy_volume - sell_volume) / total
                result['flow_imbalance'] = round(imbalance, 4)
                
                # Determine pressure
                threshold = self.config['imbalance_threshold']
                if imbalance > threshold:
                    result['flow_pressure'] = 'BUY'
                    result['pressure_score'] = min(100, int(abs(imbalance) * 100))
                    result['reasons'].append(f"Buy pressure: {abs(imbalance):.2f}")
                elif imbalance < -threshold:
                    result['flow_pressure'] = 'SELL'
                    result['pressure_score'] = min(100, int(abs(imbalance) * 100))
                    result['reasons'].append(f"Sell pressure: {abs(imbalance):.2f}")
                else:
                    result['flow_pressure'] = 'NEUTRAL'
                    result['pressure_score'] = 30
            
            # Detect aggressive orders (large trades)
            for trade in trades:
                qty = float(trade.get('quantity', 0))
                if qty > avg_qty * self.config['aggressive_threshold']:
                    if trade.get('is_buyer_maker', False):
                        agg_sell += qty
                    else:
                        agg_buy += qty
            
            result['aggressive_buy_volume'] = round(agg_buy, 4)
            result['aggressive_sell_volume'] = round(agg_sell, 4)
            
            # Confidence level
            if result['pressure_score'] >= 70:
                result['confidence'] = 'HIGH'
            elif result['pressure_score'] >= 40:
                result['confidence'] = 'MEDIUM'
            else:
                result['confidence'] = 'LOW'
            
        except Exception as e:
            self.logger.error(f"OrderFlow analysis error: {e}")
            result['reasons'].append(f'ERROR: {str(e)}')
        
        return result
    
    def analyze_flow_sequence(self, trades: List[Dict], window: int = 10) -> Dict:
        """
        Analyze flow sequence to detect patterns
        
        Returns:
            Dict with sequence analysis
        """
        result = {
            'buy_sell_ratio': 0.0,
            'aggressive_ratio': 0.0,
            'flow_sequence': [],
            'sequence_type': 'NEUTRAL',
            'strength': 0
        }
        
        if len(trades) < window:
            return result
        
        try:
            # Analyze last N trades
            recent = trades[-window:]
            
            buy_count = 0
            sell_count = 0
            agg_count = 0
            
            for trade in recent:
                qty = float(trade.get('quantity', 0))
                if trade.get('is_buyer_maker', False):
                    sell_count += 1
                else:
                    buy_count += 1
                
                avg_qty = sum(float(t.get('quantity', 0)) for t in recent) / len(recent)
                if qty > avg_qty * self.config['aggressive_threshold']:
                    agg_count += 1
            
            total = buy_count + sell_count
            if total > 0:
                result['buy_sell_ratio'] = round(buy_count / sell_count, 2) if sell_count > 0 else 99
                result['aggressive_ratio'] = round(agg_count / total, 2)
            
            # Determine sequence type
            if buy_count > sell_count * 1.5:
                result['sequence_type'] = 'BUY_RUSH'
                result['strength'] = min(100, int((buy_count / total) * 100))
                result['flow_sequence'] = ['BUY'] * buy_count + ['SELL'] * sell_count
            elif sell_count > buy_count * 1.5:
                result['sequence_type'] = 'SELL_RUSH'
                result['strength'] = min(100, int((sell_count / total) * 100))
                result['flow_sequence'] = ['SELL'] * sell_count + ['BUY'] * buy_count
            
        except Exception as e:
            self.logger.error(f"Flow sequence error: {e}")
        
        return result
    
    def get_flow_summary(self, trades: List[Dict]) -> Dict:
        """
        Get comprehensive flow summary
        """
        analysis = self.analyze_trades(trades)
        sequence = self.analyze_flow_sequence(trades)
        
        # Determine overall pressure
        if analysis['flow_pressure'] == 'BUY' and sequence['sequence_type'] in ['BUY_RUSH', 'NEUTRAL']:
            overall = 'BUY'
        elif analysis['flow_pressure'] == 'SELL' and sequence['sequence_type'] in ['SELL_RUSH', 'NEUTRAL']:
            overall = 'SELL'
        else:
            overall = analysis['flow_pressure']
        
        # Calculate flow strength
        if sequence['strength'] > 0:
            flow_strength = (analysis['pressure_score'] + sequence['strength']) / 2
        else:
            flow_strength = analysis['pressure_score']
        
        return {
            **analysis,
            'sequence': sequence,
            'overall_pressure': overall,
            'flow_strength': flow_strength
        }


# ============================================================
# SIMPLE WRAPPER FUNCTIONS
# ============================================================

def analyze_order_flow(trades: List[Dict]) -> Dict:
    """
    Simple wrapper for order flow analysis
    
    Args:
        trades: List of trade dicts
        
    Returns:
        Dict with flow analysis
    """
    analyzer = OrderFlowAnalyzer()
    return analyzer.get_flow_summary(trades)


def get_flow_pressure(trades: List[Dict]) -> Dict:
    """
    Get simplified flow pressure result
    
    Returns:
        Dict with side, score, confidence
    """
    result = analyze_order_flow(trades)
    
    return {
        'side': result.get('overall_pressure', 'NEUTRAL'),
        'score': result.get('flow_strength', 0),
        'confidence': result.get('confidence', 'LOW'),
        'buy_volume': result.get('buy_volume', 0),
        'sell_volume': result.get('sell_volume', 0),
        'imbalance': result.get('flow_imbalance', 0),
        'reasons': result.get('reasons', [])
    }


# ============================================================
# MOCK TRADE DATA GENERATOR (FOR TESTING)
# ============================================================

def generate_mock_trades(n: int = 50, bias: str = 'NEUTRAL') -> List[Dict]:
    """
    Generate mock trade data for testing
    """
    trades = []
    price = 100.0
    
    for i in range(n):
        if bias == 'BUY':
            price += random.uniform(-0.1, 0.3)
        elif bias == 'SELL':
            price += random.uniform(-0.3, 0.1)
        else:
            price += random.uniform(-0.2, 0.2)
        
        price = max(90, min(110, price))
        
        qty = random.uniform(0.1, 5.0)
        is_sell = random.random() > (0.6 if bias == 'BUY' else 0.4 if bias == 'SELL' else 0.5)
        
        trades.append({
            'price': round(price, 2),
            'quantity': round(qty, 4),
            'time': datetime.now().isoformat(),
            'is_buyer_maker': is_sell
        })
    
    return trades


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("ORDER FLOW ENGINE - TEST")
    print("=" * 60)
    
    # Test with different scenarios
    scenarios = {
        'NEUTRAL': generate_mock_trades(50, 'NEUTRAL'),
        'BUY': generate_mock_trades(50, 'BUY'),
        'SELL': generate_mock_trades(50, 'SELL')
    }
    
    for name, trades in scenarios.items():
        print(f"\nTesting {name} scenario...")
        result = analyze_order_flow(trades)
        
        print(f"   Pressure: {result.get('overall_pressure')}")
        print(f"   Score: {result.get('flow_strength')}")
        print(f"   Confidence: {result.get('confidence')}")
        print(f"   Buy/Sell: {result.get('buy_volume')} / {result.get('sell_volume')}")
        print(f"   Imbalance: {result.get('flow_imbalance')}")
        print(f"   Reasons: {result.get('reasons', [])[:3]}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)