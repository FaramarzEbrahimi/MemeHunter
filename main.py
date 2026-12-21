# ============================================================
# MEMEHUNTER V8.9 FINAL - ANDROID EDITION
# ============================================================

import os
import sys
import time
import traceback
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import MAX_WORKERS
from api.top_movers import get_candidates
from scanners_v75.v8_engine import process_v8_symbol
from telegram_bot import send_telegram

try:
    from core.orderbook_collector import stop_all_collectors as stop_all_orderbook_collectors
    ORDERBOOK_STOP_AVAILABLE = True
except:
    ORDERBOOK_STOP_AVAILABLE = False
    def stop_all_orderbook_collectors():
        pass

AI_ENABLED = False
PLAN_ANALYSIS_ENABLED = False
BACKTEST_AVAILABLE = False
SCAN_INTERVAL = 15 * 60
EARLY_MIN_SCORE = 70


def get_project_root():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def valid_signal(trade):
    if not trade:
        return False
    direction = trade.get("direction", "WATCH")
    if direction not in ("LONG", "SHORT"):
        return False
    try:
        confidence = float(trade.get("confidence", trade.get("direction_confidence", 0)) or 0)
    except:
        confidence = 0
    try:
        hunter_score = float(trade.get("hunter_score", trade.get("score", 0)) or 0)
    except:
        hunter_score = 0
    level = trade.get("signal_level", trade.get("level", ""))
    if hunter_score >= 75 and confidence >= 70:
        return True
    if hunter_score >= 65 and confidence >= 80:
        return True
    if level == "ELITE" and confidence >= 75:
        return True
    return False


def build_telegram_message(signal):
    level = signal.get("level", "")
    if level not in ["ELITE", "STRONG"]:
        return None
    reasons = signal.get("reasons", [])
    if not isinstance(reasons, list):
        reasons = [str(reasons)]
    features = signal.get("features", {})
    vol_ratio = features.get("volume_ratio", 0)
    oi_rel = features.get("oi_relationship", "NEUTRAL")
    vol_accel = features.get("volume_acceleration", 0)
    sweep = features.get("sweep_detected", False)
    sweep_type = features.get("sweep_type", "None")
    features_text = ""
    if vol_ratio > 0:
        features_text += f"\n\nVolume Ratio: {vol_ratio}x"
    if oi_rel != "NEUTRAL" and oi_rel:
        features_text += f"\nOI Relationship: {oi_rel}"
    if vol_accel != 0:
        features_text += f"\nVolume Acceleration: {vol_accel}"
    if sweep:
        features_text += f"\nSweep Detected: {sweep_type}"
    if not features_text:
        features_text = "\nNo features available"
    return f"""

🚀 <b>MemeHunter V8.9 FINAL Signal</b>


<b>Symbol:</b>
{signal.get('symbol','')}


<b>Direction:</b>
{signal.get('direction','')}


<b>Level:</b>
{signal.get('level','')}


<b>Score:</b>
{signal.get('score',0)}


<b>Confidence:</b>
{signal.get('confidence',0)}


📊 <b>FEATURES</b>{features_text}

<b>Entry:</b>
{signal.get('entry_zone','N/A')}


<b>Stop Loss:</b>
{signal.get('stop_loss','N/A')}


<b>TP1:</b>
{signal.get('tp1','N/A')}


<b>TP2:</b>
{signal.get('tp2','N/A')}


<b>Reasons:</b>

{', '.join(reasons)}


<i>{signal.get('time','')}</i>

"""


def analyze_symbol(symbol):
    start = time.time()
    try:
        print("\nAnalyzing", symbol)
        result = process_v8_symbol(symbol)
        if not result:
            return None
        trade = result.get("trade", {})
        if not trade:
            return None
        if not valid_signal(trade):
            print(symbol, "FILTERED")
            return None
        hunter_data = result.get("hunter_score", {})
        if not isinstance(hunter_data, dict):
            hunter_data = {}
        score = trade.get("hunter_score", hunter_data.get("total_score", 0))
        try:
            score = float(score)
        except:
            score = 0
        confidence = trade.get("direction_confidence", trade.get("confidence", 0))
        try:
            confidence = float(confidence)
        except:
            confidence = 0
        features = result.get("features", {}) or {}
        trade_features = trade.get("features", {})
        if trade_features:
            features.update(trade_features)
        decision = result.get("decision", {})
        if decision:
            decision_features = decision.get("features", {})
            if decision_features:
                features.update(decision_features)
        signal = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "symbol": symbol,
            "direction": trade.get("direction", "UNKNOWN"),
            "level": trade.get("signal_level", trade.get("level", "")),
            "score": round(score, 2),
            "confidence": round(confidence, 2),
            "hunter_score": hunter_data,
            "entry_zone": trade.get("entry_zone", "N/A"),
            "stop_loss": trade.get("stop_loss", "N/A"),
            "tp1": trade.get("tp1", "N/A"),
            "tp2": trade.get("tp2", "N/A"),
            "reasons": trade.get("reasons", []),
            "decision": result.get("decision", {}),
            "features": features,
            "ai_review": {"success": False, "approved": False, "confidence": 0, "risk": "LOW", "summary": "AI DISABLED"},
            "plan_analysis": {"error": "PLAN ANALYSIS DISABLED", "all_plans": [], "primary_plan": None}
        }
        elapsed = round(time.time() - start, 2)
        print(symbol, "|", signal["direction"], "|", signal["level"], "| SCORE:", signal["score"], "|", elapsed, "s")
        return signal
    except Exception as e:
        print("ERROR", symbol, e)
        traceback.print_exc()
        return None


def run_scan():
    print("\n" + "=" * 60)
    print("NEW SCAN", datetime.now())
    print("=" * 60)
    try:
        candidates = get_candidates()
        if not candidates:
            print("NO CANDIDATES")
            return
        symbols = []
        for candidate in candidates:
            if isinstance(candidate, dict):
                symbol = candidate.get("symbol")
                if symbol:
                    symbols.append(symbol)
            elif isinstance(candidate, str):
                symbols.append(candidate)
        if not symbols:
            print("NO SYMBOLS EXTRACTED")
            return
        print("TOTAL CANDIDATES:", len(symbols))
        signals = []
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(analyze_symbol, symbol): symbol for symbol in symbols}
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    result = future.result()
                    if result:
                        signals.append(result)
                except Exception as e:
                    print("THREAD ERROR", symbol, e)
        if ORDERBOOK_STOP_AVAILABLE:
            try:
                stop_all_orderbook_collectors()
            except Exception as e:
                print("STOP COLLECTORS ERROR:", e)
        if not signals:
            print("NO VALID SIGNALS")
            return
        signals.sort(key=lambda x: float(x.get("score", 0) or 0), reverse=True)
        for signal in signals:
            level = signal.get("level", "")
            if level in ["ELITE", "STRONG"]:
                try:
                    message = build_telegram_message(signal)
                    if message:
                        send_telegram(message)
                        print(f"TELEGRAM SENT ({level})")
                except Exception as e:
                    print("TELEGRAM ERROR:", e)
    except Exception as e:
        print("SCAN ERROR:", e)
        traceback.print_exc()


def main():
    print("MEMEHUNTER ANDROID - STARTING")
    while True:
        try:
            t = threading.Thread(target=run_scan, daemon=True)
            t.start()
            t.join()
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("MAIN LOOP ERROR", e)
            traceback.print_exc()
        time.sleep(SCAN_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("MEMEHUNTER CLOSED")
    except Exception as e:
        print("FATAL ERROR:", e)
        traceback.print_exc()
import mini_pandas
