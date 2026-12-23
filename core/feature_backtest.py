"""
Module: core/feature_backtest.py
Purpose: Statistical Validation of Features
Phase 4 - Statistical Validation

Validates each feature's effectiveness using historical data.
Tests:
- Volume Acceleration
- OI/Price Relationship
- Combined Features
"""

import logging
import mini_pandas as pd
import mini_numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

from api.klines import get_klines
from api.open_interest import get_current_oi

logger = logging.getLogger(__name__)


@dataclass
class BacktestResult:
    """Backtest result container"""
    feature_name: str = ""
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    total_profit: float = 0.0
    total_loss: float = 0.0
    net_profit: float = 0.0
    profit_factor: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    max_drawdown: float = 0.0
    sharpe_ratio: float = 0.0
    trades: List[Dict] = field(default_factory=list)


class FeatureBacktest:
    """
    Feature backtesting engine
    """
    
    def __init__(self, symbol: str, lookback_days: int = 30):
        self.symbol = symbol
        self.lookback_days = lookback_days
        self.data = None
        self.oi_data = None
        
    def load_data(self) -> bool:
        """
        Load historical data for backtest
        """
        try:
            # Load Klines
            end_time = datetime.now()
            start_time = end_time - timedelta(days=self.lookback_days)
            
            # Get 15-minute candles
            candles = get_klines(
                self.symbol,
                interval='15m',
                limit=30 * 24 * 4  # 30 days * 24 hours * 4 (15min)
            )
            
            if not candles or len(candles) < 100:
                logger.error(f"Not enough data for {self.symbol}")
                return False
            
            # Convert to DataFrame
            df = pd.DataFrame(candles, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                'taker_buy_quote', 'ignore'
            ])
            
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df['close'] = df['close'].astype(float)
            df['volume'] = df['volume'].astype(float)
            df['quote_volume'] = df['quote_volume'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            
            self.data = df
            
            # Load OI data (historical OI is limited, use current as proxy)
            # For actual backtest, you'd need historical OI data
            # This is a simplified version
            try:
                oi = get_current_oi(self.symbol)
                self.oi_data = {'current': oi, 'historical': []}
            except:
                self.oi_data = {'current': 0, 'historical': []}
            
            logger.info(f"Loaded {len(df)} candles for {self.symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading data for {self.symbol}: {e}")
            return False
    
    def test_volume_acceleration(
        self,
        lookback: int = 10,
        threshold: float = 0.5,
        take_profit: float = 0.02,
        stop_loss: float = 0.01
    ) -> BacktestResult:
        """
        Backtest Volume Acceleration feature
        
        Args:
            lookback: Period for acceleration calculation
            threshold: Minimum acceleration to trigger signal
            take_profit: Take profit percentage
            stop_loss: Stop loss percentage
        """
        result = BacktestResult(feature_name="Volume_Acceleration")
        
        if self.data is None or len(self.data) < lookback * 2:
            return result
        
        trades = []
        position = None
        entry_price = 0
        entry_time = None
        
        for i in range(lookback * 2, len(self.data)):
            # Calculate volume acceleration
            recent = self.data['quote_volume'].iloc[i-lookback:i].mean()
            older = self.data['quote_volume'].iloc[i-lookback*2:i-lookback].mean()
            
            if older > 0:
                acceleration = (recent - older) / older
            else:
                acceleration = 0
            
            current_price = self.data['close'].iloc[i]
            current_time = self.data['timestamp'].iloc[i]
            
            # Trading logic
            if position is None:
                # Look for entry signal
                if acceleration > threshold:
                    # Enter LONG
                    position = 'LONG'
                    entry_price = current_price
                    entry_time = current_time
                    
            else:
                # Check for exit
                if position == 'LONG':
                    price_change = (current_price - entry_price) / entry_price
                    
                    if price_change >= take_profit:
                        # Take profit
                        profit = price_change
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': profit,
                            'type': 'TAKE_PROFIT'
                        })
                        position = None
                        
                    elif price_change <= -stop_loss:
                        # Stop loss
                        profit = price_change
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': profit,
                            'type': 'STOP_LOSS'
                        })
                        position = None
        
        # Close any open position
        if position is not None:
            final_price = self.data['close'].iloc[-1]
            price_change = (final_price - entry_price) / entry_price
            trades.append({
                'entry_time': entry_time,
                'exit_time': self.data['timestamp'].iloc[-1],
                'entry_price': entry_price,
                'exit_price': final_price,
                'direction': position,
                'profit': price_change,
                'type': 'CLOSE'
            })
        
        # Calculate statistics
        result.trades = trades
        result.total_trades = len(trades)
        
        if result.total_trades > 0:
            profits = [t['profit'] for t in trades]
            winning_trades = [p for p in profits if p > 0]
            losing_trades = [p for p in profits if p <= 0]
            
            result.winning_trades = len(winning_trades)
            result.losing_trades = len(losing_trades)
            result.win_rate = len(winning_trades) / result.total_trades if result.total_trades > 0 else 0
            
            result.total_profit = sum(winning_trades) if winning_trades else 0
            result.total_loss = abs(sum(losing_trades)) if losing_trades else 0
            result.net_profit = result.total_profit - result.total_loss
            result.profit_factor = result.total_profit / result.total_loss if result.total_loss > 0 else float('inf')
            result.avg_win = result.total_profit / len(winning_trades) if winning_trades else 0
            result.avg_loss = result.total_loss / len(losing_trades) if losing_trades else 0
            
            # Calculate max drawdown
            cumulative = np.cumsum([0] + profits)
            running_max = np.maximum.accumulate(cumulative)
            drawdown = cumulative - running_max
            result.max_drawdown = abs(min(drawdown))
            
            # Calculate Sharpe Ratio (assuming risk-free rate = 0)
            if len(profits) > 1:
                std_profit = np.std(profits)
                if std_profit > 0:
                    result.sharpe_ratio = np.mean(profits) / std_profit * np.sqrt(252)
        
        return result
    
    def test_oi_price_relationship(
        self,
        lookback: int = 10,
        divergence_threshold: float = 0.05,
        take_profit: float = 0.02,
        stop_loss: float = 0.01
    ) -> BacktestResult:
        """
        Backtest OI/Price Relationship feature
        
        Args:
            lookback: Period for relationship calculation
            divergence_threshold: Minimum divergence to trigger signal
            take_profit: Take profit percentage
            stop_loss: Stop loss percentage
        """
        result = BacktestResult(feature_name="OI_Price_Relationship")
        
        if self.data is None or len(self.data) < lookback * 2:
            return result
        
        if not self.oi_data or self.oi_data.get('current', 0) == 0:
            # Cannot test without OI data
            return result
        
        trades = []
        position = None
        entry_price = 0
        entry_time = None
        
        # Use current OI as baseline (simplified)
        base_oi = self.oi_data.get('current', 0)
        
        for i in range(lookback * 2, len(self.data)):
            # Calculate price momentum
            recent_price = self.data['close'].iloc[i-lookback:i].mean()
            older_price = self.data['close'].iloc[i-lookback*2:i-lookback].mean()
            
            if older_price > 0:
                price_momentum = (recent_price - older_price) / older_price
            else:
                price_momentum = 0
            
            # Simulate OI change (using volume as proxy when OI historical not available)
            recent_volume = self.data['quote_volume'].iloc[i-lookback:i].mean()
            older_volume = self.data['quote_volume'].iloc[i-lookback*2:i-lookback].mean()
            
            if older_volume > 0:
                oi_momentum = (recent_volume - older_volume) / older_volume
            else:
                oi_momentum = 0
            
            current_price = self.data['close'].iloc[i]
            current_time = self.data['timestamp'].iloc[i]
            
            # Detect divergence
            divergence = abs(price_momentum - oi_momentum)
            
            # Trading logic
            if position is None:
                # Look for entry signal
                if divergence > divergence_threshold:
                    if oi_momentum > 0 and price_momentum < 0:
                        # Bullish divergence: OI up, price down
                        position = 'LONG'
                        entry_price = current_price
                        entry_time = current_time
                    elif oi_momentum < 0 and price_momentum > 0:
                        # Bearish divergence: OI down, price up
                        position = 'SHORT'
                        entry_price = current_price
                        entry_time = current_time
                    
            else:
                # Check for exit
                if position == 'LONG':
                    price_change = (current_price - entry_price) / entry_price
                    
                    if price_change >= take_profit:
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': price_change,
                            'type': 'TAKE_PROFIT'
                        })
                        position = None
                        
                    elif price_change <= -stop_loss:
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': price_change,
                            'type': 'STOP_LOSS'
                        })
                        position = None
                        
                elif position == 'SHORT':
                    price_change = (entry_price - current_price) / entry_price
                    
                    if price_change >= take_profit:
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': price_change,
                            'type': 'TAKE_PROFIT'
                        })
                        position = None
                        
                    elif price_change <= -stop_loss:
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': current_time,
                            'entry_price': entry_price,
                            'exit_price': current_price,
                            'direction': position,
                            'profit': price_change,
                            'type': 'STOP_LOSS'
                        })
                        position = None
        
        # Close any open position
        if position is not None:
            final_price = self.data['close'].iloc[-1]
            if position == 'LONG':
                price_change = (final_price - entry_price) / entry_price
            else:
                price_change = (entry_price - final_price) / entry_price
                
            trades.append({
                'entry_time': entry_time,
                'exit_time': self.data['timestamp'].iloc[-1],
                'entry_price': entry_price,
                'exit_price': final_price,
                'direction': position,
                'profit': price_change,
                'type': 'CLOSE'
            })
        
        # Calculate statistics
        result.trades = trades
        result.total_trades = len(trades)
        
        if result.total_trades > 0:
            profits = [t['profit'] for t in trades]
            winning_trades = [p for p in profits if p > 0]
            losing_trades = [p for p in profits if p <= 0]
            
            result.winning_trades = len(winning_trades)
            result.losing_trades = len(losing_trades)
            result.win_rate = len(winning_trades) / result.total_trades if result.total_trades > 0 else 0
            
            result.total_profit = sum(winning_trades) if winning_trades else 0
            result.total_loss = abs(sum(losing_trades)) if losing_trades else 0
            result.net_profit = result.total_profit - result.total_loss
            result.profit_factor = result.total_profit / result.total_loss if result.total_loss > 0 else float('inf')
            result.avg_win = result.total_profit / len(winning_trades) if winning_trades else 0
            result.avg_loss = result.total_loss / len(losing_trades) if losing_trades else 0
            
            # Calculate max drawdown
            cumulative = np.cumsum([0] + profits)
            running_max = np.maximum.accumulate(cumulative)
            drawdown = cumulative - running_max
            result.max_drawdown = abs(min(drawdown))
            
            # Calculate Sharpe Ratio
            if len(profits) > 1:
                std_profit = np.std(profits)
                if std_profit > 0:
                    result.sharpe_ratio = np.mean(profits) / std_profit * np.sqrt(252)
        
        return result
    
    def run_full_backtest(
        self,
        symbol: str,
        lookback_days: int = 30
    ) -> Dict[str, BacktestResult]:
        """
        Run full backtest for all features
        
        Args:
            symbol: Trading symbol
            lookback_days: Days of historical data
            
        Returns:
            Dictionary of backtest results
        """
        self.symbol = symbol
        self.lookback_days = lookback_days
        
        if not self.load_data():
            return {}
        
        results = {}
        
        # Test Volume Acceleration
        logger.info(f"Testing Volume Acceleration for {symbol}...")
        results['volume_acceleration'] = self.test_volume_acceleration(
            lookback=10,
            threshold=0.5,
            take_profit=0.02,
            stop_loss=0.01
        )
        
        # Test OI/Price Relationship
        logger.info(f"Testing OI/Price Relationship for {symbol}...")
        results['oi_price_relationship'] = self.test_oi_price_relationship(
            lookback=10,
            divergence_threshold=0.05,
            take_profit=0.02,
            stop_loss=0.01
        )
        
        return results
    
    def generate_report(self, results: Dict[str, BacktestResult]) -> str:
        """
        Generate backtest report
        """
        report = []
        report.append("=" * 70)
        report.append(f"FEATURE BACKTEST REPORT - {self.symbol}")
        report.append("=" * 70)
        report.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Lookback Period: {self.lookback_days} days")
        report.append("")
        
        for feature_name, result in results.items():
            report.append("-" * 70)
            report.append(f"FEATURE: {feature_name}")
            report.append("-" * 70)
            report.append(f"Total Trades:      {result.total_trades}")
            report.append(f"Winning Trades:    {result.winning_trades}")
            report.append(f"Losing Trades:     {result.losing_trades}")
            report.append(f"Win Rate:          {result.win_rate * 100:.2f}%")
            report.append(f"Net Profit:        {result.net_profit * 100:.2f}%")
            report.append(f"Profit Factor:     {result.profit_factor:.2f}")
            report.append(f"Avg Win:           {result.avg_win * 100:.2f}%")
            report.append(f"Avg Loss:          {result.avg_loss * 100:.2f}%")
            report.append(f"Max Drawdown:      {result.max_drawdown * 100:.2f}%")
            report.append(f"Sharpe Ratio:      {result.sharpe_ratio:.2f}")
            
            # Validation result
            if result.total_trades < 10:
                status = "⚠️ INSUFFICIENT DATA"
            elif result.win_rate >= 0.55 and result.sharpe_ratio >= 1.0 and result.max_drawdown <= 0.20:
                status = "✅ PASSED"
            else:
                status = "❌ FAILED"
            
            report.append(f"Validation Status: {status}")
            report.append("")
            
            # Show sample trades
            if result.trades and len(result.trades) > 0:
                report.append("Sample Trades (first 5):")
                report.append("  #   Entry Time          Exit Time           Dir   Profit    Type")
                report.append("  " + "-" * 70)
                for i, trade in enumerate(result.trades[:5]):
                    entry = trade['entry_time'].strftime('%m-%d %H:%M') if hasattr(trade['entry_time'], 'strftime') else str(trade['entry_time'])
                    exit_t = trade['exit_time'].strftime('%m-%d %H:%M') if hasattr(trade['exit_time'], 'strftime') else str(trade['exit_time'])
                    report.append(f"  {i+1:2d}  {entry:<18} {exit_t:<18} {trade['direction']:<6} {trade['profit']*100:>6.2f}%   {trade['type']}")
                report.append("")
        
        report.append("=" * 70)
        report.append("END OF REPORT")
        report.append("=" * 70)
        
        return "\n".join(report)


# ============================================================
# STANDALONE FUNCTIONS
# ============================================================

def run_feature_backtest(symbol: str, lookback_days: int = 30) -> Dict[str, BacktestResult]:
    """
    Run feature backtest for a symbol
    
    Args:
        symbol: Trading symbol
        lookback_days: Days of historical data
        
    Returns:
        Dictionary of backtest results
    """
    backtest = FeatureBacktest(symbol, lookback_days)
    return backtest.run_full_backtest(symbol, lookback_days)


def validate_features(symbol: str, lookback_days: int = 30) -> bool:
    """
    Validate features for a symbol
    
    Args:
        symbol: Trading symbol
        lookback_days: Days of historical data
        
    Returns:
        True if features pass validation
    """
    results = run_feature_backtest(symbol, lookback_days)
    
    if not results:
        return False
    
    passed = 0
    total = len(results)
    
    for feature_name, result in results.items():
        if result.total_trades >= 10:
            if result.win_rate >= 0.55 and result.sharpe_ratio >= 1.0 and result.max_drawdown <= 0.20:
                passed += 1
    
    return passed >= total * 0.7  # 70% of features must pass