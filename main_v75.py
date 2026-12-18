# ============================================================
# MEMEHUNTER V8.9 FINAL
# TOP MOVERS AUTO SCANNER
#
# AI REVIEWER INTEGRATION
# OLLAMA + QWEN
#
# AI فقط لایه تایید است
# بدون تغییر Decision Engine
# بدون تغییر Hunter Score
#
# FIXED: WATCH signals completely removed from the system
# FIXED: Only STRONG and ELITE signals are processed
# FIXED: Only STRONG and ELITE saved to Excel
# FIXED: ELITE and STRONG sent to Telegram (changed from only ELITE)
# FIXED: MFE and MAE removed from Telegram messages (only in backtest)
# FIXED: Removed DEBUG TRADE print
# FIXED: Stop OrderBook collectors after each scan
# FIXED: Added Liquidation Pressure to Telegram FEATURES
# FIXED: Added Order Flow Imbalance to Telegram FEATURES
#
# NEW: AI PLAN DETECTION (فقط برای تحلیل)
# ============================================================


import os
import sys
import time
import traceback


from datetime import datetime


from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)



print("\n" + "=" * 60)
print("MEMEHUNTER V8.9 FINAL")
print("TOP MOVERS AUTO SCANNER")
print("AI REVIEWER ENABLED")
print("=" * 60)



# ============================================================
# CONFIG
# ============================================================


from config import MAX_WORKERS



# ============================================================
# API
# ============================================================


from api.top_movers import get_candidates

from api.excel_logger import save_signal



# ============================================================
# ENGINE
# ============================================================


from scanners_v75.v8_engine import process_v8_symbol



# ============================================================
# ORDER BOOK COLLECTOR - FOR CLEANUP
# ============================================================


try:
    from core.orderbook_collector import stop_all_collectors as stop_all_orderbook_collectors
    ORDERBOOK_STOP_AVAILABLE = True
except:
    ORDERBOOK_STOP_AVAILABLE = False
    def stop_all_orderbook_collectors():
        pass


# ============================================================
# AI REVIEWER
# ============================================================


AI_ENABLED = True


try:

    from scanners_v75.ai.ai_manager import AIManager

    from scanners_v75.ai_signal_adapter import (
        build_ai_signal_context
    )


    ai_manager = AIManager()


    print(
        "AI MODULE LOADED"
    )


except Exception as e:


    AI_ENABLED = False

    ai_manager = None


    print(
        "AI MODULE DISABLED:",
        e
    )




# ============================================================
# AI PLAN DETECTION - فقط برای تحلیل، هیچ دخالتی در تصمیم ندارد
# ============================================================

PLAN_ANALYSIS_ENABLED = True

try:
    from scanners_v75.ai.plans.adapter import analyze_plan
    print("PLAN ANALYSIS MODULE LOADED")
except Exception as e:
    PLAN_ANALYSIS_ENABLED = False
    print("PLAN ANALYSIS MODULE DISABLED:", e)


# ============================================================
# TELEGRAM
# ============================================================


from telegram_bot import send_telegram




# ============================================================
# BACKTEST IMPORT FIX
# ============================================================


BACKTEST_AVAILABLE = False

run_backtest = None

build_report = None



try:


    from core.backtest_engine import run_backtest

    from core.backtest_report import build_report

    from core.backtest_auditor import run_audit


    BACKTEST_AVAILABLE = True


    print(
        "BACKTEST MODULE LOADED"
    )



except Exception as e:


    print(
        "BACKTEST IMPORT ERROR:",
        repr(e)
    )


    traceback.print_exc()


    BACKTEST_AVAILABLE = False




# ============================================================
# SETTINGS
# ============================================================


SCAN_INTERVAL = 15 * 60


BACKTEST_INTERVAL = 12 * 60 * 60


EARLY_MIN_SCORE = 70



last_backtest_time = 0




# ============================================================
# PROJECT ROOT
# ============================================================


def get_project_root():


    if getattr(
        sys,
        "frozen",
        False
    ):


        exe_dir = os.path.dirname(
            sys.executable
        )



        if os.path.exists(
            os.path.join(
                exe_dir,
                "core"
            )
        ):

            return exe_dir



        parent_dir = os.path.dirname(
            exe_dir
        )


        if os.path.exists(
            os.path.join(
                parent_dir,
                "core"
            )
        ):

            return parent_dir



        return exe_dir




    return os.path.dirname(
        os.path.abspath(__file__)
    )




# ============================================================
# AUTO BACKTEST
# ============================================================


def run_auto_analytics():


    global last_backtest_time



    now = time.time()



    if now - last_backtest_time < BACKTEST_INTERVAL:

        return




    print("\n")

    print("=" * 60)

    print(
        "AUTO BACKTEST + REPORT"
    )

    print("=" * 60)




    try:


        if not BACKTEST_AVAILABLE:


            print(
                "BACKTEST NOT AVAILABLE"
            )


            return

        result = run_backtest()



        print(
            "BACKTEST COMPLETE"
        )



        if build_report:


            build_report()


            print(
                "REPORT COMPLETE"
            )



        run_audit()


        print(
            "AUDIT COMPLETE"
        )



        last_backtest_time = now




    except Exception as e:


        print(
            "AUTO ANALYTICS ERROR:",
            e
        )


        traceback.print_exc()

# ============================================================
# SIGNAL VALIDATION - ONLY STRONG AND ELITE
# ============================================================


def valid_signal(trade):


    if not trade:

        return False



    direction = trade.get(
        "direction",
        "WATCH"
    )



    if direction not in (
        "LONG",
        "SHORT"
    ):

        return False




    try:

        confidence = float(
            trade.get(
                "confidence",
                trade.get(
                    "direction_confidence",
                    0
                )
            )
            or 0
        )

    except:

        confidence = 0




    try:

        hunter_score = float(
            trade.get(
                "hunter_score",
                trade.get(
                    "score",
                    0
                )
            )
            or 0
        )

    except:

        hunter_score = 0




    level = trade.get(
        "signal_level",
        trade.get(
            "level",
            ""
        )
    )


    # ====================================================
    # FIX: ONLY STRONG and ELITE - WATCH completely removed
    # ====================================================

    if hunter_score >= 75 and confidence >= 70:   # STRONG/ELITE
        return True

    if hunter_score >= 65 and confidence >= 80:   # STRONG (high confidence)
        return True

    if level == "ELITE" and confidence >= 75:     # ELITE
        return True

    return False




# ============================================================
# TELEGRAM FORMAT - ELITE AND STRONG (WITHOUT MFE/MAE)
# ============================================================


def build_telegram_message(signal):


    # ========================================================
    # FIX: ELITE and STRONG signals are sent to Telegram
    # ========================================================
    level = signal.get("level", "")

    if level not in ["ELITE", "STRONG"]:
        return None


    reasons = signal.get(
        "reasons",
        []
    )


    if not isinstance(
        reasons,
        list
    ):

        reasons = [
            str(reasons)
        ]


    # ========================================================
    # Extract features from signal
    # ========================================================

    features = signal.get("features", {})

    if not features or features.get("volume_ratio", 0) == 0:
        decision = signal.get("decision", {})
        if decision:
            features = decision.get("features", {})
            if features:
                signal["features"] = features

    if not features or features.get("volume_ratio", 0) == 0:
        smart_money = signal.get("smart_money", {})
        if isinstance(smart_money, dict):
            raw = smart_money.get("raw", {})
            features = raw.get("features", {})
            if not features:
                features = smart_money.get("features", {})

    if not features or features.get("volume_ratio", 0) == 0:
        decision = signal.get("decision", {})
        smart_money = decision.get("smart_money", {})
        raw = smart_money.get("raw", {})
        
        features = {
            "volume_ratio": signal.get("volume_ratio", 0) or decision.get("volume_ratio", 0),
            "oi_relationship": signal.get("oi_relationship", "NEUTRAL") or decision.get("oi_relationship", "NEUTRAL"),
            "volume_acceleration": signal.get("volume_acceleration", 0),
            "sweep_detected": signal.get("sweep_detected", False),
            "sweep_type": signal.get("sweep_type", None),
            "last_price": signal.get("price", 0)
        }
        
        if smart_money and isinstance(smart_money, dict):
            sweep = smart_money.get("sweep", {})
            if sweep and sweep.get("sweep", False):
                features["sweep_detected"] = True
                features["sweep_type"] = sweep.get("type", "UNKNOWN")
        
        if raw and isinstance(raw, dict):
            sweep = raw.get("sweep", {})
            if sweep and sweep.get("sweep", False):
                features["sweep_detected"] = True
                features["sweep_type"] = sweep.get("type", "UNKNOWN")

        signal["features"] = features

    vol_ratio = features.get("volume_ratio", 0)
    oi_rel = features.get("oi_relationship", "NEUTRAL")
    vol_accel = features.get("volume_acceleration", 0)
    sweep = features.get("sweep_detected", False)
    sweep_type = features.get("sweep_type", "None")
    vol_spike = features.get("volume_spike", False)
    
    # ========================================================
    # NEW: Extract Liquidation Pressure
    # ========================================================
    liquidation_side = features.get("liquidation_side", None)
    liquidation_score = features.get("liquidation_score", 0)
    liquidation_confidence = features.get("liquidation_confidence", "LOW")
    
    # ========================================================
    # NEW: Extract Order Flow Imbalance
    # ========================================================
    flow_imbalance = features.get("flow_imbalance", 0)
    flow_pressure = features.get("flow_pressure", "NEUTRAL")

    # ========================================================
    # FIX: MFE and MAE REMOVED from Telegram
    # They are ONLY kept in backtest files
    # ========================================================

    features_text = ""
    
    # Volume Ratio
    if vol_ratio > 0:
        features_text += f"\n\nVolume Ratio: {vol_ratio}x"
    
    # OI Relationship
    if oi_rel != "NEUTRAL" and oi_rel:
        features_text += f"\nOI Relationship: {oi_rel}"
    
    # Volume Acceleration
    if vol_accel != 0:
        features_text += f"\nVolume Acceleration: {vol_accel}"
    
    # Sweep
    if sweep:
        features_text += f"\nSweep Detected: {sweep_type}"
    
    # Volume Spike
    if vol_spike:
        features_text += f"\nVolume Spike: True"
    
    # ========================================================
    # NEW: Liquidation Pressure
    # ========================================================
    if liquidation_side and liquidation_side != "NONE":
        liq_text = f"\nLiquidation Pressure: {liquidation_side} ({liquidation_confidence})"
        features_text += liq_text
    
    # ========================================================
    # NEW: Order Flow Imbalance
    # ========================================================
    if abs(flow_imbalance) > 0.1:
        flow_text = f"\nFlow Imbalance: {flow_imbalance:.2f} ({flow_pressure})"
        features_text += flow_text
    
    if not features_text:
        features_text = "\nNo features available"

    # ========================================================
    # FIX: MFE/MAE SECTION COMPLETELY REMOVED from Telegram
    # ========================================================

    ai_text = ""

    ai = signal.get(
        "ai_review",
        {}
    )


    if isinstance(
        ai,
        dict
    ) and ai.get(
        "success",
        False
    ):



        ai_text = f"""

🤖 AI REVIEW

Approved: {ai.get('approved')}
AI Confidence: {ai.get('confidence')}%
Risk: {ai.get('risk')}
Summary: {ai.get('summary')}"""


    # ========================================================
    # NEW: PLAN ANALYSIS - نسخه ۱ (شماره پلن + لاتین + فارسی)
    # ========================================================
    
    plan_text = ""
    plan_analysis = signal.get("plan_analysis", {})
    
    if plan_analysis and isinstance(plan_analysis, dict):
        primary = plan_analysis.get("primary_plan")
        secondary = plan_analysis.get("secondary_plan")
        
        if primary:
            plan_key = primary.get("plan", "UNKNOWN")
            plan_name_fa = primary.get("name", "UNKNOWN")
            match_pct = primary.get("match_percent", 0)
            family = primary.get("family", "UNKNOWN")
            risk = primary.get("risk", "UNKNOWN")
            
            # تبدیل PLAN_1_ACCUMULATION_DUMP → PLAN 1 ACCUMULATION DUMP
            plan_name_en = plan_key.replace("_", " ")
            
            plan_text = f"""

📊 PLAN ANALYSIS
{plan_name_en} ({plan_name_fa}) → {match_pct}%
Family: {family}
Risk: {risk}"""
            
            if secondary:
                sec_key = secondary.get("plan", "UNKNOWN")
                sec_name_fa = secondary.get("name", "UNKNOWN")
                sec_match = secondary.get("match_percent", 0)
                sec_name_en = sec_key.replace("_", " ")
                plan_text += f"""
Secondary: {sec_name_en} ({sec_name_fa}) → {sec_match}%"""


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

{ai_text}

{plan_text}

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




# ============================================================
# ANALYZE SYMBOL
# ============================================================


def analyze_symbol(symbol):


    start = time.time()



    try:



        print(
            "\nAnalyzing",
            symbol
        )



        result = process_v8_symbol(

            symbol

        )



        if not result:

            return None




        trade = result.get(
            "trade",
            {}
        )

        # ====================================================
        # FIX: REMOVED DEBUG TRADE
        # ====================================================

        if not trade:

            return None




        if not valid_signal(trade):


            print(

                symbol,

                "FILTERED"

            )


            return None




        hunter_data = result.get(
            "hunter_score",
            {}
        )



        if not isinstance(
            hunter_data,
            dict
        ):

            hunter_data = {}




        score = trade.get(

            "hunter_score",

            hunter_data.get(
                "total_score",
                0
            )

        )



        try:

            score = float(score)

        except:

            score = 0




        confidence = trade.get(

            "direction_confidence",

            trade.get(
                "confidence",
                0
            )

        )



        try:

            confidence = float(confidence)

        except:

            confidence = 0




        # ====================================================
        # Extract features from result and decision
        # ====================================================

        features = {}

        features = result.get("features", {})
        if not features:
            features = {}

        trade_features = trade.get("features", {})
        if trade_features:
            features.update(trade_features)

        decision = result.get("decision", {})
        if decision:
            decision_features = decision.get("features", {})
            if decision_features:
                features.update(decision_features)

        if decision:
            smart_money = decision.get("smart_money", {})
            if isinstance(smart_money, dict):
                raw = smart_money.get("raw", {})
                if raw:
                    sweep = raw.get("sweep", {})
                    if sweep and sweep.get("sweep", False):
                        features["sweep_detected"] = True
                        features["sweep_type"] = sweep.get("type", "UNKNOWN")
                        features["sweep_price"] = sweep.get("price", 0)

        trade_smart_money = trade.get("smart_money", {})
        if isinstance(trade_smart_money, dict):
            sweep = trade_smart_money.get("sweep", {})
            if sweep and sweep.get("sweep", False):
                features["sweep_detected"] = True
                features["sweep_type"] = sweep.get("type", "UNKNOWN")
                features["sweep_price"] = sweep.get("price", 0)

        if "volume_ratio" not in features or features["volume_ratio"] == 0:
            features["volume_ratio"] = trade.get("volume_ratio", 0)
        if "oi_relationship" not in features or not features["oi_relationship"]:
            features["oi_relationship"] = trade.get("oi_relationship", "NEUTRAL")
        if "volume_acceleration" not in features:
            features["volume_acceleration"] = trade.get("volume_acceleration", 0)
        if "sweep_detected" not in features:
            features["sweep_detected"] = trade.get("sweep_detected", False)
        if "sweep_type" not in features:
            features["sweep_type"] = trade.get("sweep_type", None)
        
        # ====================================================
        # NEW: Extract Liquidation Pressure
        # ====================================================
        if "liquidation_side" not in features:
            features["liquidation_side"] = trade.get("liquidation_side", None)
        if "liquidation_score" not in features:
            features["liquidation_score"] = trade.get("liquidation_score", 0)
        if "liquidation_confidence" not in features:
            features["liquidation_confidence"] = trade.get("liquidation_confidence", "LOW")
        
        # ====================================================
        # NEW: Extract Order Flow Imbalance
        # ====================================================
        if "flow_imbalance" not in features:
            features["flow_imbalance"] = trade.get("flow_imbalance", 0)
        if "flow_pressure" not in features:
            features["flow_pressure"] = trade.get("flow_pressure", "NEUTRAL")

        if "last_price" not in features or features["last_price"] == 0:
            price = trade.get("price", 0)
            if price == 0:
                price = trade.get("entry", 0)
            if price == 0:
                price = trade.get("entry_zone", {}).get("high", 0) if isinstance(trade.get("entry_zone"), dict) else 0
            if price == 0:
                price = trade.get("atr", 0) * 100
                if price == 0:
                    price = 1.0
            features["last_price"] = price

        # ====================================================
        # FIX: MFE and MAE kept in signal but NOT sent to Telegram
        # They are only used for backtest and internal tracking
        # ====================================================
        mfe = trade.get("mfe", 0)
        mae = trade.get("mae", 0)
        
        # Try from hunter_data
        if mfe == 0 and mae == 0:
            mfe = hunter_data.get("mfe", 0)
            mae = hunter_data.get("mae", 0)
        
        # Try from decision
        if mfe == 0 and mae == 0 and decision:
            mfe = decision.get("mfe", 0)
            mae = decision.get("mae", 0)


        signal = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "symbol": symbol,
            "direction": trade.get("direction", "UNKNOWN"),
            "level": trade.get("signal_level", trade.get("level", "")),
            "score": round(score, 2),
            "confidence": round(confidence, 2),
            "hunter_score": hunter_data,
            "market_score": hunter_data.get("market_structure", {}).get("score", 0),
            "derivatives_score": hunter_data.get("derivatives", {}).get("score", 0),
            "exhaustion_score": hunter_data.get("exhaustion", {}).get("score", 0),
            "entry_zone": trade.get("entry_zone", "N/A"),
            "stop_loss": trade.get("stop_loss", "N/A"),
            "tp1": trade.get("tp1", "N/A"),
            "tp2": trade.get("tp2", "N/A"),
            "reasons": trade.get("reasons", []),
            "decision": result.get("decision", {}),
            "features": features,
            "volume_ratio": features.get("volume_ratio", 0),
            "oi_relationship": features.get("oi_relationship", "NEUTRAL"),
            "volume_acceleration": features.get("volume_acceleration", 0),
            "sweep_detected": features.get("sweep_detected", False),
            "sweep_type": features.get("sweep_type", None),
            "price": features.get("last_price", 0),
            "mfe": mfe,
            "mae": mae,
            # ================================================
            # NEW: Liquidation and Flow fields
            # ================================================
            "liquidation_side": features.get("liquidation_side", None),
            "liquidation_score": features.get("liquidation_score", 0),
            "liquidation_confidence": features.get("liquidation_confidence", "LOW"),
            "flow_imbalance": features.get("flow_imbalance", 0),
            "flow_pressure": features.get("flow_pressure", "NEUTRAL")
        }


        # ====================================================
        # AI REVIEW
        # ====================================================


        if AI_ENABLED and ai_manager:


            try:


                smart_money_data = result.get(
                    "smart_money",
                    {}
                )


                if not smart_money_data:


                    smart_money_data = (
                        signal.get(
                            "decision",
                            {}
                        )
                        .get(
                            "smart_money",
                            {}
                        )
                    )



                ai_context = build_ai_signal_context(


                    symbol,


                    signal.get(
                        "hunter_score",
                        {}
                    ),


                    signal.get(
                        "decision",
                        {}
                    ),


                    smart_money_data


                )



                ai_result = ai_manager.review_signal(


                    ai_context


                )



                if hasattr(
                    ai_result,
                    "to_dict"
                ):


                    ai_result = ai_result.to_dict()



                signal["ai_review"] = ai_result



            except Exception as e:



                signal["ai_review"] = {


                    "success":
                        False,


                    "approved":
                        False,


                    "confidence":
                        0,


                    "risk":
                        "UNKNOWN",


                    "summary":
                        "AI ERROR",


                    "error":
                        str(e)

                }



                traceback.print_exc()



        else:


            signal["ai_review"] = {


                "success":
                    False,


                "approved":
                    False,


                "confidence":
                    0,


                "risk":
                    "DISABLED",


                "summary":
                    "AI DISABLED"

            }


        # ====================================================
        # NEW: PLAN ANALYSIS - فقط برای تحلیل، هیچ دخالتی در تصمیم ندارد
        # ====================================================
        
        if PLAN_ANALYSIS_ENABLED:
            try:
                plan_result = analyze_plan(
                    signal,
                    result.get("decision", {}),
                    hunter_data,
                    features
                )
                signal["plan_analysis"] = plan_result
            except Exception as e:
                print(f"PLAN ANALYSIS ERROR for {symbol}: {e}")
                signal["plan_analysis"] = {
                    "error": str(e),
                    "all_plans": [],
                    "primary_plan": None
                }
        else:
            signal["plan_analysis"] = {
                "error": "PLAN ANALYSIS DISABLED",
                "all_plans": [],
                "primary_plan": None
            }


        elapsed = round(

            time.time() - start,

            2

        )



        print(

            symbol,

            "|",

            signal["direction"],

            "|",

            signal["level"],

            "| SCORE:",

            signal["score"],

            "| AI:",

            signal["ai_review"].get(
                "approved",
                False
            ),

            "|",

            elapsed,

            "s"

        )




        return signal




    except Exception as e:


        print(

            "ERROR",

            symbol,

            e

        )


        traceback.print_exc()



        return None

# ============================================================
# RUN SCAN
# ============================================================


def run_scan():

    print("\n")
    print("=" * 60)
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
        print("SYMBOLS:", symbols[:10], "..." if len(symbols) > 10 else "")

        signals = []

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(analyze_symbol, symbol): symbol
                for symbol in symbols
            }

            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    result = future.result()
                    if result:
                        signals.append(result)
                except Exception as e:
                    print("THREAD ERROR", symbol, e)

        # ====================================================
        # FIX: Stop OrderBook collectors after scan
        # ====================================================
        if ORDERBOOK_STOP_AVAILABLE:
            try:
                stop_all_orderbook_collectors()
                print("ORDER BOOK COLLECTORS STOPPED")
            except Exception as e:
                print("STOP COLLECTORS ERROR:", e)

        print("\n")
        print("=" * 60)
        print("FINAL SIGNALS")
        print("=" * 60)

        if not signals:
            print("NO VALID SIGNALS")
            return

        signals.sort(
            key=lambda x: float(x.get("score", 0) or 0),
            reverse=True
        )

        for signal in signals:
            print("\n")
            print(signal)

            level = signal.get("level", "")

            # ====================================================
            # FIX: Only STRONG and ELITE saved to Excel
            # ====================================================
            if level in ["STRONG", "ELITE"]:
                try:
                    save_signal(signal)
                    print("EXCEL SAVED")
                except Exception as e:
                    print("EXCEL ERROR:", e)
            else:
                print(f"EXCEL SKIPPED (Level: {level})")

            # ====================================================
            # FIX: ELITE and STRONG sent to Telegram
            # ====================================================
            if level in ["ELITE", "STRONG"]:
                try:
                    message = build_telegram_message(signal)
                    if message:
                        send_telegram(message)
                        print(f"TELEGRAM SENT ({level})")
                    else:
                        print(f"TELEGRAM SKIPPED ({level})")
                except Exception as e:
                    print("TELEGRAM ERROR:", e)
            else:
                print(f"TELEGRAM SKIPPED (Level: {level})")

    except Exception as e:
        print("SCAN ERROR:", e)
        traceback.print_exc()


# ============================================================
# MAIN LOOP
# ============================================================


def main():



    print(

        "TOP MOVERS MODE ACTIVE"

    )



    print(

        "AUTO LOOP EVERY 15 MINUTES"

    )



    print(

        "AI REVIEW LAYER ACTIVE"

    )




    while True:



        try:



            run_auto_analytics()


            run_scan()







        except KeyboardInterrupt:



            print()

            print(

                "SCANNER STOPPED BY USER"

            )


            break





        except Exception as e:



            print(

                "MAIN LOOP ERROR",

                e

            )


            traceback.print_exc()



        print()



        print(

            "WAITING FOR NEXT SCAN"

        )



        print(

            "NEXT SCAN IN 15 MINUTES"

        )







        try:



            time.sleep(

                SCAN_INTERVAL

            )



        except KeyboardInterrupt:



            print()

            print(

                "EXIT REQUEST RECEIVED"

            )


            break




# ============================================================
# START
# ============================================================


if __name__ == "__main__":


    try:



        main()




    except KeyboardInterrupt:



        print()

        print(

            "MEMEHUNTER CLOSED"

        )




    except Exception as e:



        print(

            "FATAL ERROR:",

            e

        )


        traceback.print_exc()




# ============================================================
# END MEMEHUNTER V8.9 FINAL
# ============================================================