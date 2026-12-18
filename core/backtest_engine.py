# ============================================================
# MEMEHUNTER V8.9
# BACKTEST ENGINE V4.6 - FIXED
#
# FIXES:
# - Dynamic HOLD MINUTES based on TIMEFRAME
# - Correct EXIT OPEN TIME
# - TIMEFRAME_MINUTES mapping added
#
# NO STRATEGY CHANGE
# NO SCORE CHANGE
# NO DECISION CHANGE
# ============================================================
# NEW: Added filter columns to output
# ============================================================

import os
import sys

from datetime import datetime

from openpyxl import (
    Workbook,
    load_workbook
)


# ============================================================
# PROJECT ROOT
# ============================================================

def get_project_root():

    if getattr(sys, "frozen", False):

        return os.path.dirname(
            sys.executable
        )

    return os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )


PROJECT_ROOT = get_project_root()


os.chdir(
    PROJECT_ROOT
)


if PROJECT_ROOT not in sys.path:

    sys.path.insert(
        0,
        PROJECT_ROOT
    )


# ============================================================
# TIMEFRAME MINUTES MAPPING
# ============================================================

TIMEFRAME_MINUTES = {
    "1m": 1,
    "3m": 3,
    "5m": 5,
    "15m": 15,
    "30m": 30,
    "1h": 60,
    "2h": 120,
    "4h": 240,
    "6h": 360,
    "8h": 480,
    "12h": 720,
    "1d": 1440
}


# ============================================================
# KLINES IMPORT
# ============================================================

KLINES_AVAILABLE = False

get_backtest_klines = None


try:

    from api.klines import get_backtest_klines

    KLINES_AVAILABLE = True


except Exception as e:

    print(
        "KLINES IMPORT ERROR:",
        e
    )



# ============================================================
# FILES
# ============================================================

DATA_DIR = os.path.join(
    PROJECT_ROOT,
    "data"
)


INPUT_FILE = os.path.join(
    DATA_DIR,
    "signals.xlsx"
)


OUTPUT_FILE = os.path.join(
    DATA_DIR,
    "backtest_results.xlsx"
)


TIMEFRAME = "3m"   # ← تغییر از 5m به 3m



# ============================================================
# HEADERS V4.6 + AI LOGGER + FILTER
# ============================================================

HEADERS = [


    "ENTRY TIME",

    "SYMBOL",

    "DIRECTION",

    "LEVEL",

    "SCORE",

    "CONFIDENCE",


    "MARKET SCORE",

    "DERIVATIVES SCORE",

    "EXHAUSTION SCORE",



    # ==========================
    # SMART MONEY
    # ==========================

    "SMART MONEY DIRECTION",

    "SMART MONEY SCORE",

    "SMART MONEY CONFIDENCE",

    "SMART MONEY REASON",



    # ==========================
    # AI LOGGER
    # ==========================

    "AI APPROVED",

    "AI CONFIDENCE",

    "AI SUMMARY",

    "AI REASON",

    "AI MODEL",

    "AI RISK",

    "AI LATENCY",



    # ==========================
    # TRADE LEVELS
    # ==========================

    "ENTRY",

    "STOP LOSS",

    "TP1",

    "TP2",



    # ==========================
    # ENTRY AUDIT
    # ==========================

    "ENTRY CANDLE INDEX",

    "ENTRY OPEN",

    "ENTRY HIGH",

    "ENTRY LOW",

    "ENTRY CLOSE",



    # ==========================
    # RESULT
    # ==========================

    "RESULT",

    "EXIT PRICE",

    "EXIT OPEN TIME",

    "EXIT TIME",

    "PNL %",


    "FIRST LEVEL HIT",


    "MFE %",

    "MAE %",


    "HOLD CANDLES",

    "EXIT CANDLE INDEX",

    "HOLD MINUTES",


    "EXIT REASON",


    "REASON",

    # ============================================================
    # NEW FILTER COLUMNS
    # ============================================================
    "FILTER_PASSED",
    "FILTER_PLAN",
    "FILTER_WEIGHT",
    "FILTER_SL_PERCENT",
    "FILTER_TP1_PERCENT",
    "FILTER_TP2_PERCENT",
    "FILTER_POSITION_SIZE",
    "FILTER_VOLUME_RATIO",
    "FILTER_EARLY_REVERSAL",
    "FILTER_SMART_MONEY_CONFIRMED",

]



# ============================================================
# SAFE HELPERS
# ============================================================


def safe_float(value):

    try:

        if value is None:

            return 0.0

        return float(value)

    except:

        return 0.0




def safe_percent(value, base):

    try:

        if base <= 0:

            return 0.0

        return (value / base) * 100

    except:

        return 0.0




def parse_entry(value):

    try:

        if value is None:

            return 0.0

        if isinstance(value, str):

            value = value.replace(" ", "")

            if "-" in value:

                parts = value.split("-")

                if len(parts) == 2:

                    return (float(parts[0]) + float(parts[1])) / 2

        return float(value)

    except:

        return 0.0




def parse_time(value):

    try:

        return datetime.strptime(
            str(value),
            "%Y-%m-%d %H:%M:%S"
        )

    except:

        return None




# ============================================================
# LOAD SIGNALS
# ============================================================


def load_signals():

    if not os.path.exists(INPUT_FILE):

        print(
            "SIGNALS NOT FOUND",
            INPUT_FILE
        )

        return []

    try:

        wb = load_workbook(
            INPUT_FILE
        )

        ws = wb.active

        headers = [
            c.value
            for c in ws[1]
        ]

        data = []

        for row in ws.iter_rows(
            min_row=2,
            values_only=True
        ):

            data.append(
                dict(
                    zip(
                        headers,
                        row
                    )
                )
            )

        return data

    except Exception as e:

        print(
            "LOAD SIGNALS ERROR:",
            e
        )

        return []


# ============================================================
# CHECK TRADE
# ============================================================

def check_trade(signal):

    symbol = signal.get(
        "SYMBOL"
    )

    direction = signal.get(
        "DIRECTION"
    )

    if not symbol:

        return None

    if direction not in (
        "LONG",
        "SHORT"
    ):

        return None

    entry_time = parse_time(
        signal.get(
            "TIME"
        )
    )

    entry = parse_entry(
        signal.get(
            "ENTRY"
        )
    )

    stop = safe_float(
        signal.get(
            "STOP LOSS"
        )
    )

    tp1 = safe_float(
        signal.get(
            "TP1"
        )
    )

    tp2 = safe_float(
        signal.get(
            "TP2"
        )
    )

    if entry <= 0:

        return None

    if not entry_time:

        return None

    if not KLINES_AVAILABLE:

        return None

    try:

        candles = get_backtest_klines(
            symbol,
            TIMEFRAME,
            entry_time,
            limit=300
        )

    except Exception as e:

        print(
            "KLINE ERROR:",
            symbol,
            e
        )

        return None

    if not candles:

        return None

    # ========================================================
    # ENTRY AUDIT
    # ========================================================

    entry_index = 0

    entry_open = 0

    entry_high = 0

    entry_low = 0

    entry_close = 0

    try:

        first = candles[0]

        entry_open = float(
            first[1]
        )

        entry_high = float(
            first[2]
        )

        entry_low = float(
            first[3]
        )

        entry_close = float(
            first[4]
        )

    except:

        pass

    result = "NO HIT"

    exit_price = entry

    exit_open_time = ""

    exit_time = ""

    first_hit = "NONE"

    exit_index = 0

    mfe = 0.0

    mae = 0.0


    # ========================================================
    # PROCESS CANDLES
    # ========================================================

    for index, candle in enumerate(candles):

        try:

            high = float(
                candle[2]
            )

            low = float(
                candle[3]
            )

            close = float(
                candle[4]
            )

            candle_time = datetime.fromtimestamp(
                candle[0] / 1000
            ).strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        except:

            continue

        if direction == "LONG":

            profit = safe_percent(
                high - entry,
                entry
            )

            loss = safe_percent(
                low - entry,
                entry
            )

        else:

            profit = safe_percent(
                entry - low,
                entry
            )

            loss = safe_percent(
                entry - high,
                entry
            )

        mfe = max(
            mfe,
            profit
        )

        mae = min(
            mae,
            loss
        )

        if direction == "LONG":

            if stop > 0 and low <= stop:

                result = "STOP LOSS"

                exit_price = stop

                first_hit = "STOP LOSS"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

            if tp2 > 0 and high >= tp2:

                result = "TP2 HIT"

                exit_price = tp2

                first_hit = "TP2"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

            if tp1 > 0 and high >= tp1:

                result = "TP1 HIT"

                exit_price = tp1

                first_hit = "TP1"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

        else:

            if stop > 0 and high >= stop:

                result = "STOP LOSS"

                exit_price = stop

                first_hit = "STOP LOSS"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

            if tp2 > 0 and low <= tp2:

                result = "TP2 HIT"

                exit_price = tp2

                first_hit = "TP2"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

            if tp1 > 0 and low <= tp1:

                result = "TP1 HIT"

                exit_price = tp1

                first_hit = "TP1"

                exit_index = index

                exit_open_time = candle_time

                exit_time = candle_time

                break

        exit_price = close

        exit_index = index

        exit_open_time = candle_time

        exit_time = candle_time

    # ========================================================
    # FINAL PNL
    # ========================================================

    if exit_price <= 0:

        exit_price = entry

    if direction == "LONG":

        pnl = safe_percent(
            exit_price - entry,
            entry
        )

    else:

        pnl = safe_percent(
            entry - exit_price,
            entry
        )

    # ========================================================
    # CALCULATE TIMEFRAME MINUTES
    # ========================================================

    tf_minutes = TIMEFRAME_MINUTES.get(TIMEFRAME, 3)  # ← تغییر پیش‌فرض به 3

    hold_candles = exit_index + 1

    hold_minutes = hold_candles * tf_minutes

    # ========================================================
    # NEW: Extract filter info from signal
    # ========================================================
    filter_passed = signal.get('FILTER_PASSED', False)
    filter_plan = signal.get('FILTER_PLAN', '')
    filter_weight = signal.get('FILTER_WEIGHT', 0)
    filter_sl_percent = signal.get('FILTER_SL_PERCENT', 0)
    filter_tp1_percent = signal.get('FILTER_TP1_PERCENT', 0)
    filter_tp2_percent = signal.get('FILTER_TP2_PERCENT', 0)
    filter_position_size = signal.get('FILTER_POSITION_SIZE', 0)
    filter_volume_ratio = signal.get('FILTER_VOLUME_RATIO', 0)
    filter_early_reversal = signal.get('FILTER_EARLY_REVERSAL', False)
    filter_smart_money = signal.get('FILTER_SMART_MONEY_CONFIRMED', False)

    return {

        # ==========================
        # AUDIT
        # ==========================

        "ENTRY CANDLE INDEX":
            entry_index,

        "ENTRY OPEN":
            round(entry_open, 8),

        "ENTRY HIGH":
            round(entry_high, 8),

        "ENTRY LOW":
            round(entry_low, 8),

        "ENTRY CLOSE":
            round(entry_close, 8),

        # ==========================
        # RESULT
        # ==========================

        "RESULT":
            result,

        "EXIT PRICE":
            round(exit_price, 8),

        "EXIT OPEN TIME":
            exit_open_time,

        "EXIT TIME":
            exit_time,

        "PNL %":
            round(pnl, 2),

        "FIRST LEVEL HIT":
            first_hit,

        "MFE %":
            round(mfe, 2),

        "MAE %":
            round(mae, 2),

        "HOLD CANDLES":
            hold_candles,

        "EXIT CANDLE INDEX":
            exit_index,

        "HOLD MINUTES":
            hold_minutes,

        "EXIT REASON":
            result,

        # ==========================
        # SMART MONEY
        # ==========================

        "SMART MONEY DIRECTION":
            signal.get(
                "SMART MONEY DIRECTION"
            ),

        "SMART MONEY SCORE":
            signal.get(
                "SMART MONEY SCORE"
            ),

        "SMART MONEY CONFIDENCE":
            signal.get(
                "SMART MONEY CONFIDENCE"
            ),

        "SMART MONEY REASON":
            signal.get(
                "SMART MONEY REASON"
            ),

        # ==========================
        # AI LOGGER
        # ==========================

        "AI APPROVED":
            signal.get(
                "AI APPROVED"
            ),

        "AI CONFIDENCE":
            signal.get(
                "AI CONFIDENCE"
            ),

        "AI SUMMARY":
            signal.get(
                "AI SUMMARY"
            ),

        "AI REASON":
            signal.get(
                "AI REASON"
            ),

        "AI MODEL":
            signal.get(
                "AI MODEL"
            ),

        "AI RISK":
            signal.get(
                "AI RISK"
            ),

        "AI LATENCY":
            signal.get(
                "AI LATENCY"
            ),

        # ============================================================
        # NEW FILTER VALUES
        # ============================================================
        "FILTER_PASSED": filter_passed,
        "FILTER_PLAN": filter_plan,
        "FILTER_WEIGHT": filter_weight,
        "FILTER_SL_PERCENT": filter_sl_percent,
        "FILTER_TP1_PERCENT": filter_tp1_percent,
        "FILTER_TP2_PERCENT": filter_tp2_percent,
        "FILTER_POSITION_SIZE": filter_position_size,
        "FILTER_VOLUME_RATIO": filter_volume_ratio,
        "FILTER_EARLY_REVERSAL": filter_early_reversal,
        "FILTER_SMART_MONEY_CONFIRMED": filter_smart_money,

    }


# ============================================================
# RUN BACKTEST
# ============================================================

def run_backtest():

    print("=" * 60)

    print(
        "MEMEHUNTER V8.9 BACKTEST ENGINE V4.6 + FILTER"
    )

    print("=" * 60)

    signals = load_signals()

    print(
        "TOTAL SIGNALS:",
        len(signals)
    )

    if not signals:

        return None

    if not os.path.exists(DATA_DIR):

        os.makedirs(
            DATA_DIR
        )

    wb = Workbook()

    ws = wb.active

    ws.title = "Backtest"

    # ========================================================
    # FINAL HEADERS WITH AI + SMART MONEY + FILTER
    # ========================================================

    FINAL_HEADERS = [

        "ENTRY TIME",

        "SYMBOL",

        "DIRECTION",

        "LEVEL",

        "SCORE",

        "CONFIDENCE",

        "MARKET SCORE",

        "DERIVATIVES SCORE",

        "EXHAUSTION SCORE",

        "ENTRY",

        "STOP LOSS",

        "TP1",

        "TP2",

        "SMART MONEY DIRECTION",

        "SMART MONEY SCORE",

        "SMART MONEY CONFIDENCE",

        "SMART MONEY REASON",

        "AI APPROVED",

        "AI CONFIDENCE",

        "AI SUMMARY",

        "AI REASON",

        "AI MODEL",

        "AI RISK",

        "AI LATENCY",

        "ENTRY CANDLE INDEX",

        "ENTRY OPEN",

        "ENTRY HIGH",

        "ENTRY LOW",

        "ENTRY CLOSE",

        "RESULT",

        "EXIT PRICE",

        "EXIT OPEN TIME",

        "EXIT TIME",

        "PNL %",

        "FIRST LEVEL HIT",

        "MFE %",

        "MAE %",

        "HOLD CANDLES",

        "EXIT CANDLE INDEX",

        "HOLD MINUTES",

        "EXIT REASON",

        "REASON",

        # ============================================================
        # NEW FILTER COLUMNS
        # ============================================================
        "FILTER_PASSED",
        "FILTER_PLAN",
        "FILTER_WEIGHT",
        "FILTER_SL_PERCENT",
        "FILTER_TP1_PERCENT",
        "FILTER_TP2_PERCENT",
        "FILTER_POSITION_SIZE",
        "FILTER_VOLUME_RATIO",
        "FILTER_EARLY_REVERSAL",
        "FILTER_SMART_MONEY_CONFIRMED",

    ]

    ws.append(
        FINAL_HEADERS
    )

    for signal in signals:

        try:

            print(
                "Testing",
                signal.get(
                    "SYMBOL"
                )
            )

            result = check_trade(
                signal
            )

            if not result:

                continue

            ws.append([

                signal.get(
                    "TIME"
                ),

                signal.get(
                    "SYMBOL"
                ),

                signal.get(
                    "DIRECTION"
                ),

                signal.get(
                    "LEVEL"
                ),

                signal.get(
                    "SCORE"
                ),

                signal.get(
                    "CONFIDENCE"
                ),

                signal.get(
                    "MARKET SCORE"
                ),

                signal.get(
                    "DERIVATIVES SCORE"
                ),

                signal.get(
                    "EXHAUSTION SCORE"
                ),

                signal.get(
                    "ENTRY"
                ),

                signal.get(
                    "STOP LOSS"
                ),

                signal.get(
                    "TP1"
                ),

                signal.get(
                    "TP2"
                ),

                result.get(
                    "SMART MONEY DIRECTION"
                ),

                result.get(
                    "SMART MONEY SCORE"
                ),

                result.get(
                    "SMART MONEY CONFIDENCE"
                ),

                result.get(
                    "SMART MONEY REASON"
                ),

                result.get(
                    "AI APPROVED"
                ),

                result.get(
                    "AI CONFIDENCE"
                ),

                result.get(
                    "AI SUMMARY"
                ),

                result.get(
                    "AI REASON"
                ),

                result.get(
                    "AI MODEL"
                ),

                result.get(
                    "AI RISK"
                ),

                result.get(
                    "AI LATENCY"
                ),

                result.get(
                    "ENTRY CANDLE INDEX"
                ),

                result.get(
                    "ENTRY OPEN"
                ),

                result.get(
                    "ENTRY HIGH"
                ),

                result.get(
                    "ENTRY LOW"
                ),

                result.get(
                    "ENTRY CLOSE"
                ),

                result.get(
                    "RESULT"
                ),

                result.get(
                    "EXIT PRICE"
                ),

                result.get(
                    "EXIT OPEN TIME"
                ),

                result.get(
                    "EXIT TIME"
                ),

                result.get(
                    "PNL %"
                ),

                result.get(
                    "FIRST LEVEL HIT"
                ),

                result.get(
                    "MFE %"
                ),

                result.get(
                    "MAE %"
                ),

                result.get(
                    "HOLD CANDLES"
                ),

                result.get(
                    "EXIT CANDLE INDEX"
                ),

                result.get(
                    "HOLD MINUTES"
                ),

                result.get(
                    "EXIT REASON"
                ),

                signal.get(
                    "REASON"
                ),

                # ============================================================
                # NEW FILTER VALUES
                # ============================================================
                result.get(
                    "FILTER_PASSED"
                ),
                result.get(
                    "FILTER_PLAN"
                ),
                result.get(
                    "FILTER_WEIGHT"
                ),
                result.get(
                    "FILTER_SL_PERCENT"
                ),
                result.get(
                    "FILTER_TP1_PERCENT"
                ),
                result.get(
                    "FILTER_TP2_PERCENT"
                ),
                result.get(
                    "FILTER_POSITION_SIZE"
                ),
                result.get(
                    "FILTER_VOLUME_RATIO"
                ),
                result.get(
                    "FILTER_EARLY_REVERSAL"
                ),
                result.get(
                    "FILTER_SMART_MONEY_CONFIRMED"
                ),

            ])

        except Exception as e:

            print(
                "TRADE ERROR:",
                signal.get(
                    "SYMBOL"
                ),
                e
            )

            continue

    wb.save(
        OUTPUT_FILE
    )

    print()

    print(
        "BACKTEST V4.6 + FILTER COMPLETE"
    )

    print(
        OUTPUT_FILE
    )

    return OUTPUT_FILE


# ============================================================
# DIRECT RUN
# ============================================================

if __name__ == "__main__":

    run_backtest()