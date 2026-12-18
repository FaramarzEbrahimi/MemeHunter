# ============================================================
# MEMEHUNTER V8.9
# BACKTEST AUDITOR V3.1 - FIXED
#
# SYNC WITH BACKTEST ENGINE V4.6
#
# FIXES:
# - Dynamic HOLD MINUTES based on TIMEFRAME
# - TIMEFRAME_MINUTES mapping added
#
# NO STRATEGY CHANGE
# NO SCORE CHANGE
# NO SIGNAL LOGIC CHANGE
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

    if getattr(
        sys,
        "frozen",
        False
    ):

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
# IMPORT KLINES
# ============================================================

try:

    from api.klines import get_backtest_klines

    KLINES_AVAILABLE = True

except Exception as e:

    print(
        "KLINES IMPORT ERROR:",
        e
    )

    KLINES_AVAILABLE = False


# ============================================================
# PATHS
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
    "backtest_audit.xlsx"
)


TIMEFRAME = "3m"   # ← تغییر از 5m به 3m


LOOK_FORWARD = 300


# ============================================================
# HEADERS
# ============================================================

HEADERS = [

    "ENTRY TIME",

    "SYMBOL",

    "DIRECTION",

    "LEVEL",

    "SCORE",

    "CONFIDENCE",

    "ENTRY",

    "STOP LOSS",

    "TP1",

    "TP2",

    "RESULT",

    "EXIT PRICE",

    "EXIT TIME",

    "PNL %",

    "FIRST LEVEL HIT",

    "FIRST HIT CANDLE",

    "FIRST HIT TIME",

    "MFE %",

    "MAE %",

    "HOLD CANDLES",

    "HOLD MINUTES",

    "EXIT REASON",

    "REASON"

]


# ============================================================
# HELPERS
# ============================================================

def safe_float(value):

    try:

        if value is None:

            return 0.0

        return float(value)

    except:

        return 0.0


def parse_entry(value):

    try:

        if isinstance(
            value,
            str
        ):

            value = value.replace(
                " ",
                ""
            )

            if "-" in value:

                parts = value.split("-")

                if len(parts) == 2:

                    return (float(parts[0]) + float(parts[1])) / 2

        return float(value)

    except:

        return 0.0


def parse_time(value):

    try:

        if isinstance(
            value,
            datetime
        ):

            return value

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

    if not os.path.exists(
        INPUT_FILE
    ):

        print(
            "SIGNALS NOT FOUND"
        )

        return []

    wb = load_workbook(
        INPUT_FILE
    )

    ws = wb.active

    headers = [
        c.value
        for c in ws[1]
    ]

    signals = []

    for row in ws.iter_rows(
        min_row=2,
        values_only=True
    ):

        signals.append(
            dict(
                zip(
                    headers,
                    row
                )
            )
        )

    return signals


# ============================================================
# CREATE OUTPUT
# ============================================================

def create_output():

    if not os.path.exists(
        DATA_DIR
    ):

        os.makedirs(
            DATA_DIR
        )

    wb = Workbook()

    ws = wb.active

    ws.title = "Audit"

    ws.append(
        HEADERS
    )

    wb.save(
        OUTPUT_FILE
    )


# ============================================================
# AUDIT TRADE
# ============================================================

def audit_trade(signal):

    symbol = signal.get(
        "SYMBOL"
    )

    direction = signal.get(
        "DIRECTION"
    )

    if direction not in (
        "LONG",
        "SHORT"
    ):

        return None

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

    entry_time = parse_time(
        signal.get(
            "ENTRY TIME",
            signal.get(
                "TIME"
            )
        )
    )

    if entry <= 0:

        return None

    if not KLINES_AVAILABLE:

        return None

    try:

        candles = get_backtest_klines(
            symbol,
            TIMEFRAME,
            entry_time,
            limit=LOOK_FORWARD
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

    result = "NO HIT"

    exit_price = entry

    exit_time = None

    first_hit = "NONE"

    first_hit_index = None

    first_hit_time = None

    mfe = 0.0

    mae = 0.0

    exit_index = 0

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
            )

        except:

            continue

        # ==========================================
        # MFE / MAE
        # ==========================================

        if direction == "LONG":

            profit = (
                (high - entry)
                /
                entry
            ) * 100

            loss = (
                (low - entry)
                /
                entry
            ) * 100

        else:

            profit = (
                (entry - low)
                /
                entry
            ) * 100

            loss = (
                (entry - high)
                /
                entry
            ) * 100

        mfe = max(
            mfe,
            profit
        )

        mae = min(
            mae,
            loss
        )

        # ==========================================
        # FIRST HIT DETECTION
        # ==========================================

        if first_hit == "NONE":

            if direction == "LONG":

                if stop > 0 and low <= stop:

                    first_hit = "STOP LOSS"

                elif tp2 > 0 and high >= tp2:

                    first_hit = "TP2"

                elif tp1 > 0 and high >= tp1:

                    first_hit = "TP1"

            else:

                if stop > 0 and high >= stop:

                    first_hit = "STOP LOSS"

                elif tp2 > 0 and low <= tp2:

                    first_hit = "TP2"

                elif tp1 > 0 and low <= tp1:

                    first_hit = "TP1"

            if first_hit != "NONE":

                first_hit_index = index

                first_hit_time = candle_time

        # ==========================================
        # FINAL EXIT
        # ==========================================

        if direction == "LONG":

            if stop > 0 and low <= stop:

                result = "STOP LOSS"

                exit_price = stop

                exit_time = candle_time

                exit_index = index

                break

            if tp2 > 0 and high >= tp2:

                result = "TP2 HIT"

                exit_price = tp2

                exit_time = candle_time

                exit_index = index

                break

            if tp1 > 0 and high >= tp1:

                result = "TP1 HIT"

                exit_price = tp1

                exit_time = candle_time

                exit_index = index

                break

        else:

            if stop > 0 and high >= stop:

                result = "STOP LOSS"

                exit_price = stop

                exit_time = candle_time

                exit_index = index

                break

            if tp2 > 0 and low <= tp2:

                result = "TP2 HIT"

                exit_price = tp2

                exit_time = candle_time

                exit_index = index

                break

            if tp1 > 0 and low <= tp1:

                result = "TP1 HIT"

                exit_price = tp1

                exit_time = candle_time

                exit_index = index

                break

        exit_price = close

        exit_time = candle_time

        exit_index = index

    # ============================================================
    # FINAL RESULT
    # ============================================================

    if direction == "LONG":

        pnl = (
            (exit_price - entry)
            /
            entry
        ) * 100

    else:

        pnl = (
            (entry - exit_price)
            /
            entry
        ) * 100

    # ============================================================
    # CALCULATE TIMEFRAME MINUTES
    # ============================================================

    tf_minutes = TIMEFRAME_MINUTES.get(TIMEFRAME, 3)  # ← تغییر پیش‌فرض به 3

    hold_candles = exit_index + 1

    hold_minutes = hold_candles * tf_minutes

    return {

        "ENTRY TIME":
            entry_time,

        "SYMBOL":
            symbol,

        "DIRECTION":
            direction,

        "LEVEL":
            signal.get(
                "LEVEL"
            ),

        "SCORE":
            signal.get(
                "SCORE"
            ),

        "CONFIDENCE":
            signal.get(
                "CONFIDENCE"
            ),

        "ENTRY":
            signal.get(
                "ENTRY"
            ),

        "STOP LOSS":
            signal.get(
                "STOP LOSS"
            ),

        "TP1":
            signal.get(
                "TP1"
            ),

        "TP2":
            signal.get(
                "TP2"
            ),

        "RESULT":
            result,

        "EXIT PRICE":
            round(
                exit_price,
                8
            ),

        "EXIT TIME":
            exit_time,

        "PNL %":
            round(
                pnl,
                2
            ),

        "FIRST LEVEL HIT":
            first_hit,

        "FIRST HIT CANDLE":
            first_hit_index,

        "FIRST HIT TIME":
            first_hit_time,

        "MFE %":
            round(
                mfe,
                2
            ),

        "MAE %":
            round(
                mae,
                2
            ),

        "HOLD CANDLES":
            hold_candles,

        "HOLD MINUTES":
            hold_minutes,

        "EXIT REASON":
            result,

        "REASON":
            signal.get(
                "REASON"
            )

    }


# ============================================================
# RUN AUDIT
# ============================================================

def run_audit():

    print()

    print("=" * 60)

    print(
        "MEMEHUNTER V8.9 BACKTEST AUDITOR V3.1"
    )

    print("=" * 60)

    signals = load_signals()

    print(
        "TOTAL AUDIT TRADES:",
        len(signals)
    )

    if not signals:

        print(
            "NO SIGNALS"
        )

        return None

    create_output()

    wb = load_workbook(
        OUTPUT_FILE
    )

    ws = wb["Audit"]

    for signal in signals:

        print(
            "Auditing",
            signal.get(
                "SYMBOL"
            )
        )

        try:

            result = audit_trade(
                signal
            )

            if not result:

                continue

            ws.append(
                [
                    result.get(
                        header
                    )
                    for header in HEADERS
                ]
            )

        except Exception as e:

            print(
                "AUDIT ERROR:",
                signal.get(
                    "SYMBOL"
                ),
                e
            )

    wb.save(
        OUTPUT_FILE
    )

    print()

    print(
        "BACKTEST AUDIT V3.1 COMPLETE"
    )

    print(
        OUTPUT_FILE
    )

    return OUTPUT_FILE


# ============================================================
# DIRECT RUN
# ============================================================

if __name__ == "__main__":

    run_audit()