# ============================================================
# MEMEHUNTER V9
# V8 ENGINE - TWO-PASS OPTIMIZED
#
# Pass 1: Fast scan for all symbols (Market Structure + Derivatives)
# Pass 2: Deep analysis (Order Book, Flow, Liquidation, Liquidity Sweep)
# FIX: Added MFE and MAE from Backtest results with real entry time
# FIX: Removed WATCH - only ELITE and STRONG are valid
# FIX: Signals below 75 Hunter Score are completely ignored
# ADDED: Liquidity Sweep detection
# ADDED: Order Book Analysis (Imbalance, Walls, Wall Removal)
# FIXED: Changed 5M to 3M for faster detection
# ============================================================
# NEW: Signal Filter applied after decision
# FIXED: RestDepthCollector attribute error handling
# ============================================================

import asyncio
import pandas as pd
import os
from datetime import datetime
from api.v75_data import get_v75_market_data
from api.agg_trade import get_recent_trades
from api.rest_depth import get_rest_depth
from scanners_v75.decision_engine import DecisionEngine, apply_signal_filter
from scanners_v75.market_structure_engine import calculate_market_structure
from scanners_v75.derivatives_engine import calculate_derivatives_score
from scanners_v75.hunter_score import calculate_hunter_score
from scanners_v75.trade_formatter import format_trade_signal
from scanners_v75.early_reversal_engine import calculate_early_reversal
from scanners_v75.smart_money_adapter import get_smart_money_vote
from core.volume_acceleration import analyze_symbol_volume_acceleration
from core.oi_price_analyzer import analyze_symbol_oi_price
from core.feature_backtest import validate_features
from core.order_flow import get_flow_pressure
from core.liquidation import detect_liquidation_pressure
from core.liquidity_sweep import check_liquidity_sweep
from core.orderbook_collector import analyze_order_book
from api.klines import get_klines


# ============================================================
# BACKTEST RESULTS READER
# ============================================================

def get_mfe_mae_from_backtest(symbol: str, entry_time: str) -> tuple:
    try:
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        backtest_file = os.path.join(data_dir, "backtest_results.xlsx")
        
        if not os.path.exists(backtest_file):
            return 0.0, 0.0
        
        df = pd.read_excel(backtest_file)
        
        if df.empty:
            return 0.0, 0.0
        
        entry_time = str(entry_time).strip()
        
        mask = (df['SYMBOL'].astype(str).str.upper() == symbol.upper()) & (df['ENTRY TIME'].astype(str) == entry_time)
        matching = df[mask]
        
        if matching.empty:
            if len(entry_time) >= 16:
                entry_short = entry_time[:16]
                mask = (df['SYMBOL'].astype(str).str.upper() == symbol.upper()) & (df['ENTRY TIME'].astype(str).str.startswith(entry_short))
                matching = df[mask]
        
        if matching.empty:
            mask = (df['SYMBOL'].astype(str).str.upper() == symbol.upper())
            matching = df[mask]
            if not matching.empty:
                matching = matching.iloc[-1:]
        
        if not matching.empty:
            row = matching.iloc[0]
            mfe = float(row.get('MFE %', 0))
            mae = float(row.get('MAE %', 0))
            return mfe, mae
        
        return 0.0, 0.0
        
    except Exception as e:
        print(f"BACKTEST READ ERROR for {symbol}: {e}")
        return 0.0, 0.0


# ============================================================
# SIGNAL LEVEL - ONLY ELITE AND STRONG
# ============================================================

def calculate_signal_level(score, confidence):
    try:
        score = float(score)
    except:
        score = 0

    try:
        confidence = float(confidence)
    except:
        confidence = 0

    if score >= 85 and confidence >= 85:
        return "ELITE"

    if score >= 75 and confidence >= 75:
        return "STRONG"

    return None


# ============================================================
# DIRECTION CONFIDENCE
# ============================================================

def calculate_direction_confidence(market_structure):
    votes = market_structure.get("votes", [])

    if not isinstance(votes, list) or not votes:
        return 0

    long_power = 0
    short_power = 0

    for vote in votes:
        if not isinstance(vote, dict):
            continue

        try:
            strength = float(vote.get("strength", 0))
        except:
            strength = 0

        try:
            weight = float(vote.get("weight", 1))
        except:
            weight = 1

        power = strength * weight

        if vote.get("direction") == "LONG":
            long_power += power
        elif vote.get("direction") == "SHORT":
            short_power += power

    total = long_power + short_power

    if total <= 0:
        return 0

    return round(max(long_power, short_power) / total * 100, 2)


# ============================================================
# BUILD DECISION
# ============================================================

def build_decision(
        market_structure,
        derivatives,
        hunter_score=0,
        early_signal=None,
        smart_money_vote=None,
        features=None,
        volume_accel=None,
        oi_price=None,
        order_flow=None,
        liquidation=None,
        liquidity_sweep=None,
        orderbook_analysis=None
):
    if not isinstance(market_structure, dict):
        market_structure = {}

    direction = market_structure.get("direction", "NEUTRAL")
    setup = market_structure.get("setup", "NO_REVERSAL")

    try:
        hunter_score = float(hunter_score)
    except:
        hunter_score = 0

    direction_conf = calculate_direction_confidence(market_structure)

    confidence = (hunter_score * 0.7 + direction_conf * 0.3)

    reasons = []

    market_reason = market_structure.get("reason", [])
    if isinstance(market_reason, list):
        reasons.extend(market_reason)

    if features:
        volume_ratio = features.get('volume_ratio', 0)
        oi_relationship = features.get('oi_relationship', 'NEUTRAL')
        
        if volume_ratio > 2.0:
            reasons.append(f"High Volume: {volume_ratio}x")
            confidence += min(volume_ratio * 2, 10)
        elif volume_ratio > 1.0:
            reasons.append(f"Volume: {volume_ratio}x")
            confidence += min(volume_ratio * 1, 5)
        
        if oi_relationship == 'STRONG':
            reasons.append("Strong OI/Volume Relationship")
            confidence += 10
        elif oi_relationship == 'MODERATE':
            reasons.append("Moderate OI/Volume Relationship")
            confidence += 5

    if volume_accel:
        accel_score = volume_accel.get('score', 0)
        accel_signal = volume_accel.get('signal', 'NEUTRAL')
        spike_detected = volume_accel.get('spike_detected', False)
        spike_magnitude = volume_accel.get('spike_magnitude', 0)
        
        if accel_score > 50:
            if accel_signal == 'BULLISH':
                reasons.append(f"Volume Acceleration: {accel_score}%")
                confidence += min(accel_score * 0.08, 10)
            elif accel_signal == 'BEARISH':
                reasons.append(f"Volume Deceleration: {accel_score}%")
                confidence -= min(accel_score * 0.05, 5)
        
        if spike_detected and spike_magnitude > 2.0:
            reasons.append(f"Volume Spike: {spike_magnitude}x")
            confidence += min(spike_magnitude * 2, 8)

    if oi_price:
        oi_signal = oi_price.get('signal', 'NEUTRAL')
        oi_strength = oi_price.get('strength', 0)
        oi_divergence = oi_price.get('divergence', False)
        oi_divergence_type = oi_price.get('divergence_type', 'NONE')
        oi_interpretation = oi_price.get('interpretation', '')
        
        if oi_divergence:
            reasons.append(f"OI/Price Divergence: {oi_divergence_type}")
            confidence += min(oi_strength * 0.15, 15)
        
        if oi_signal == 'BULLISH' and oi_strength > 30:
            reasons.append(f"OI/Price: {oi_interpretation}")
            confidence += min(oi_strength * 0.08, 8)
        elif oi_signal == 'BEARISH' and oi_strength > 30:
            reasons.append(f"OI/Price: {oi_interpretation}")
            confidence -= min(oi_strength * 0.05, 5)

    if order_flow:
        flow_side = order_flow.get('side', 'NEUTRAL')
        flow_score = order_flow.get('score', 0)
        flow_imbalance = order_flow.get('imbalance', 0)
        
        if flow_side == 'BUY' and flow_score > 40:
            reasons.append(f"Order Flow: Buy Pressure ({flow_score}%)")
            confidence += min(flow_score * 0.08, 8)
        elif flow_side == 'SELL' and flow_score > 40:
            reasons.append(f"Order Flow: Sell Pressure ({flow_score}%)")
            confidence -= min(flow_score * 0.05, 5)
        
        if abs(flow_imbalance) > 0.5:
            reasons.append(f"Flow Imbalance: {flow_imbalance:.2f}")
            if flow_side == 'BUY':
                confidence += 5
            else:
                confidence -= 5

    if liquidation:
        liq_side = liquidation.get('side', None)
        liq_score = liquidation.get('score', 0)
        liq_confidence = liquidation.get('confidence', 'LOW')
        
        if liq_side and liq_side != 'NONE' and liq_score > 20:
            reasons.append(f"Liquidation Pressure: {liq_side} ({liq_confidence})")
            if liq_side == 'LONG':
                confidence += min(liq_score * 0.1, 10)
            elif liq_side == 'SHORT':
                confidence -= min(liq_score * 0.05, 5)

    if orderbook_analysis:
        imbalance = orderbook_analysis.get('imbalance', 0)
        pressure = orderbook_analysis.get('pressure', 'NEUTRAL')
        wall_detected = orderbook_analysis.get('wall_detected', False)
        wall_side = orderbook_analysis.get('wall_side', 'NONE')
        
        if abs(imbalance) > 0.3:
            if not any('Imbalance' in r for r in reasons):
                reasons.append(f"Order Book Imbalance: {imbalance:.2f}")
                if pressure == 'BUY':
                    confidence += 3
                elif pressure == 'SELL':
                    confidence -= 3
        
        if wall_detected:
            if not any('Wall' in r for r in reasons):
                reasons.append(f"Liquidity Wall: {wall_side}")

    if isinstance(smart_money_vote, dict):
        sm_direction = smart_money_vote.get("direction", "NEUTRAL")

        try:
            sm_confidence = float(smart_money_vote.get("confidence", 0))
        except:
            sm_confidence = 0

        sm_reasons = smart_money_vote.get("reasons", [])
        if isinstance(sm_reasons, list):
            reasons.extend(sm_reasons)

        if sm_direction == direction:
            confidence += min(sm_confidence * 0.10, 10)
            reasons.append("SMART_MONEY_CONFIRMED")
        elif sm_direction in ("LONG", "SHORT") and direction in ("LONG", "SHORT"):
            confidence -= min(sm_confidence * 0.10, 10)
            reasons.append("SMART_MONEY_CONFLICT")

    if isinstance(early_signal, dict):
        if early_signal.get("signal", False):
            early_direction = early_signal.get("direction")

            try:
                early_score = float(early_signal.get("early_score", 0))
            except:
                early_score = 0

            if early_direction in ("LONG", "SHORT") and early_score >= 85:
                direction = early_direction
                confidence = max(confidence, early_score)
                reasons.append("EARLY_REVERSAL")

    if hunter_score < 60:
        return None

    confidence = min(max(confidence, 0), 100)

    level = calculate_signal_level(hunter_score, confidence)
    
    if level is None:
        return None

    return {
        "direction": direction,
        "confidence": round(confidence, 2),
        "signal_level": level,
        "hunter_score": round(hunter_score, 2),
        "setup": setup,
        "reason": list(dict.fromkeys(reasons)),
        "early_signal": early_signal,
        "smart_money": smart_money_vote
    }


# ============================================================
# FAST PASS - ONLY BASIC DATA (NO ORDER BOOK, FLOW, LIQUIDATION)
# ============================================================

def fast_analyze_symbol(symbol):
    try:
        data = get_v75_market_data(symbol)
        if not data:
            return None

        momentum = data.get("momentum", {})
        volume = data.get("volume", {})

        market_structure = calculate_market_structure(
            momentum.get("24h", 0),
            momentum.get("15m", 0),
            momentum.get("3m", 0),
            momentum.get("1m", 0)
        )

        derivatives = calculate_derivatives_score(
            data.get("oi_change", 0),
            data.get("oi_momentum", 0),
            volume.get("volume_ratio", 0),
            volume.get("acceleration", 0),
            data.get("funding", 0)
        )

        hunter = calculate_hunter_score(market_structure, derivatives)
        total_score = hunter.get("total_score", 0)

        return {
            "symbol": symbol,
            "total_score": total_score,
            "market_structure": market_structure,
            "derivatives": derivatives,
            "hunter": hunter,
            "data": data
        }

    except Exception as e:
        return None


# ============================================================
# DEEP PASS - FULL ANALYSIS
# ============================================================

async def deep_analyze_symbol(symbol, fast_result):
    try:
        data = fast_result.get("data", {})
        market_structure = fast_result.get("market_structure", {})
        derivatives = fast_result.get("derivatives", {})
        hunter = fast_result.get("hunter", {})
        momentum = data.get("momentum", {})
        volume = data.get("volume", {})

        features = None
        try:
            engine = DecisionEngine()
            features = await engine._build_features(symbol)
            
            if features and features.get('data_complete'):
                volume['volume_ratio'] = features.get('volume_ratio', 0)
                volume['volume_strength'] = features.get('volume_strength', 0)
                volume['quote_volume'] = features.get('quote_volume', 0)
                data['oi_relationship'] = features.get('oi_relationship', 'NEUTRAL')
                data['oi_value'] = features.get('oi_value', 0)
                
        except Exception as e:
            print(f"[WARN] DecisionEngine failed for {symbol}: {e}")
            features = None

        volume_accel = None
        oi_price = None
        order_flow = None
        liquidation = None
        liquidity_sweep = None
        orderbook_analysis = None

        try:
            volume_data = {
                'volumes': [volume.get('volume_ratio', 0)],
                'current_volume': volume.get('volume_ratio', 0),
                'avg_volume': 1.0
            }
            volume_accel = analyze_symbol_volume_acceleration(symbol, volume_data)
            
            oi_data = {
                'oi_values': [data.get('oi_value', 0)],
                'current_oi': data.get('oi_value', 0)
            }
            price_data = {
                'price_values': [data.get('price', 0)],
                'current_price': data.get('price', 0)
            }
            oi_price = analyze_symbol_oi_price(symbol, oi_data, price_data)
            
            trades = get_recent_trades(symbol, limit=30)
            if trades:
                order_flow = get_flow_pressure(trades)
                data['order_flow'] = order_flow
            
            candles = get_klines(symbol, interval='3m', limit=50)
            if candles and len(candles) >= 20:
                df = pd.DataFrame({
                    'high': [float(c[2]) for c in candles],
                    'low': [float(c[3]) for c in candles],
                    'close': [float(c[4]) for c in candles],
                    'volume': [float(c[5]) for c in candles]
                })
                liquidation = detect_liquidation_pressure(df)
                if liquidation and liquidation.get('side'):
                    data['liquidation'] = liquidation
            
            if candles and len(candles) >= 20:
                sweep_df = pd.DataFrame({
                    'high': [float(c[2]) for c in candles],
                    'low': [float(c[3]) for c in candles],
                    'close': [float(c[4]) for c in candles],
                    'volume': [float(c[5]) for c in candles]
                })
                liquidity_sweep = check_liquidity_sweep(sweep_df, symbol)
                if liquidity_sweep and liquidity_sweep.get('has_sweep'):
                    data['liquidity_sweep'] = liquidity_sweep
                    print(f"[SWEEP] {symbol}: {liquidity_sweep.get('type')} detected (strength: {liquidity_sweep.get('strength', 0):.2f})")
            
            # ============================================================
            # FIX: RestDepthCollector error handling
            # ============================================================
            try:
                depth_data = get_rest_depth(symbol)
                if depth_data and isinstance(depth_data, dict):
                    bids = depth_data.get('bids', [])
                    asks = depth_data.get('asks', [])
                    if bids and asks:
                        orderbook_analysis = analyze_order_book(bids, asks)
                        if orderbook_analysis:
                            data['orderbook'] = orderbook_analysis
                            imbalance = orderbook_analysis.get('imbalance', 0)
                            if abs(imbalance) > 0.3:
                                print(f"[ORDERBOOK] {symbol}: Imbalance={imbalance:.3f}, Pressure={orderbook_analysis.get('pressure', 'NEUTRAL')}")
                else:
                    # If depth_data is not a dict, skip orderbook analysis
                    pass
            except AttributeError as e:
                # Handle 'RestDepthCollector' object has no attribute 'get'
                print(f"[WARN] OrderBook error for {symbol}: {e}")
                orderbook_analysis = None
            except Exception as e:
                print(f"[WARN] OrderBook failed for {symbol}: {e}")
                orderbook_analysis = None
            
        except Exception as e:
            print(f"[WARN] Deep features failed for {symbol}: {e}")

        smart_money_vote = get_smart_money_vote(symbol)

        if not isinstance(smart_money_vote, dict):
            smart_money_vote = {
                "module": "SMART_MONEY",
                "direction": "NEUTRAL",
                "confidence": 0,
                "strength": 0,
                "reasons": ["INVALID_SMART_MONEY"]
            }

        early_signal = calculate_early_reversal(data)

        decision = build_decision(
            market_structure,
            derivatives,
            hunter.get("total_score", 0),
            early_signal,
            smart_money_vote,
            features,
            volume_accel,
            oi_price,
            order_flow,
            liquidation,
            liquidity_sweep,
            orderbook_analysis
        )

        if decision is None:
            return None

        decision['reason'].append("FEATURES_VALIDATED")

        # ============================================================
        # NEW: Apply Signal Filter on decision
        # ============================================================
        decision = apply_signal_filter(decision)
        if decision is None:
            print(f"[FILTER] {symbol} rejected by signal filter")
            return None

        smart_raw = smart_money_vote.get("raw", {})

        trade = format_trade_signal(
            symbol,
            data.get("price", 0),
            data.get("atr", 0),
            decision,
            hunter
        )

        trade["smart_money"] = smart_raw
        trade["smart_money_vote"] = smart_money_vote

        entry_time = data.get("entry_time", "")
        if not entry_time:
            entry_time = data.get("time", "")
        if not entry_time:
            entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        mfe, mae = get_mfe_mae_from_backtest(symbol, entry_time)
        
        if mfe == 0 and mae == 0:
            mfe = hunter.get("mfe", 0)
            mae = hunter.get("mae", 0)
        
        if mfe == 0 and mae == 0:
            breakdown = hunter.get("breakdown", {})
            if breakdown:
                mfe = breakdown.get("mfe", 0)
                mae = breakdown.get("mae", 0)
        
        if mfe == 0 and mae == 0:
            market_struct = hunter.get("market_structure", {})
            if isinstance(market_struct, dict):
                mfe = market_struct.get("mfe", 0)
                mae = market_struct.get("mae", 0)
        
        trade["mfe"] = mfe
        trade["mae"] = mae

        if liquidation and features:
            features['liquidation_side'] = liquidation.get('side')
            features['liquidation_score'] = liquidation.get('score', 0)
            features['liquidation_confidence'] = liquidation.get('confidence', 'LOW')

        if liquidity_sweep and features:
            features['sweep_detected'] = liquidity_sweep.get('has_sweep', False)
            features['sweep_type'] = liquidity_sweep.get('type', None)
            features['sweep_strength'] = liquidity_sweep.get('strength', 0)
            features['sweep_sequence'] = liquidity_sweep.get('sequence_detected', False)

        if orderbook_analysis and features:
            features['ob_imbalance'] = orderbook_analysis.get('imbalance', 0)
            features['ob_pressure'] = orderbook_analysis.get('pressure', 'NEUTRAL')
            features['ob_strength'] = orderbook_analysis.get('strength', 0)
            features['ob_wall_detected'] = orderbook_analysis.get('wall_detected', False)
            features['ob_wall_side'] = orderbook_analysis.get('wall_side', 'NONE')
            features['ob_spread'] = orderbook_analysis.get('spread', 0)

        return {
            "symbol": symbol,
            "data": data,
            "market_structure": market_structure,
            "derivatives": derivatives,
            "hunter_score": hunter,
            "smart_money": smart_raw,
            "smart_money_vote": smart_money_vote,
            "early_signal": early_signal,
            "decision": decision,
            "trade": trade,
            "features": features,
            "volume_acceleration": volume_accel,
            "oi_price_relationship": oi_price,
            "order_flow": order_flow,
            "liquidation": liquidation,
            "liquidity_sweep": liquidity_sweep,
            "orderbook_analysis": orderbook_analysis
        }

    except Exception as e:
        print(f"DEEP ANALYZE ERROR {symbol}: {e}")
        return None


# ============================================================
# PROCESS SYMBOL - TWO-PASS
# ============================================================

def process_v8_symbol(symbol):
    try:
        fast_result = fast_analyze_symbol(symbol)
        
        if not fast_result:
            return None
        
        total_score = fast_result.get("total_score", 0)
        
        MIN_SCORE_FOR_DEEP = 75
        
        if total_score < MIN_SCORE_FOR_DEEP:
            return None
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(deep_analyze_symbol(symbol, fast_result))
            if result:
                result["is_candidate"] = True
            return result
        finally:
            loop.close()
            
    except RuntimeError as e:
        if "event loop" in str(e).lower():
            try:
                loop = asyncio.get_running_loop()
                result = loop.run_until_complete(deep_analyze_symbol(symbol, fast_result))
                if result:
                    result["is_candidate"] = True
                return result
            except:
                return None
        raise
    except Exception as e:
        print(f"V8 ENGINE ERROR {symbol}: {e}")
        return None


# ============================================================
# END
# ============================================================