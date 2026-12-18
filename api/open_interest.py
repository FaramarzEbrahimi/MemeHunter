# ============================================================
# MEMEHUNTER V7.5
# Open Interest API Engine
# Connection Layer V2
#
# FIXED: Better error handling and logging
# ============================================================

from api.binance_client import get


# ============================================================
# Current Open Interest
# ============================================================

def get_current_oi(symbol):

    try:

        data = get(
            "/fapi/v1/openInterest",
            params={
                "symbol": symbol
            },
            timeout=10
        )

        return float(
            data.get(
                "openInterest",
                0
            )
        )

    except Exception as e:

        print(
            "OI REQUEST ERROR:",
            symbol,
            e
        )

        return 0.0


# ============================================================
# Historical Open Interest
# ============================================================

def get_oi_history(symbol):

    try:

        data = get(
            "/futures/data/openInterestHist",
            params={
                "symbol": symbol,
                "period": "5m",
                "limit": 10
            },
            timeout=10
        )

        if isinstance(data, list):
            return data

        return []

    except Exception as e:

        print(
            "OI HISTORY ERROR:",
            symbol,
            e
        )

        return []


# ============================================================
# OI Change
# ============================================================

def calculate_oi_change(history):

    if len(history) < 2:
        return 0.0

    try:

        first = float(
            history[0].get(
                "sumOpenInterest",
                0
            )
        )

        last = float(
            history[-1].get(
                "sumOpenInterest",
                0
            )
        )

        if first == 0:
            return 0.0

        return round(
            ((last - first) / first) * 100,
            3
        )

    except Exception as e:

        print(
            "OI CHANGE ERROR:",
            e
        )

        return 0.0


# ============================================================
# MAIN
# ============================================================

def get_open_interest(symbol):

    try:

        current_oi = get_current_oi(symbol)
        history = get_oi_history(symbol)

        # Log for debugging
        if not history:
            print(
                "OI HISTORY EMPTY FOR:",
                symbol
            )

        oi_change = calculate_oi_change(history)
        oi_momentum = oi_change

        return {
            "oi": current_oi,
            "oi_change": oi_change,
            "oi_momentum": oi_momentum
        }

    except Exception as e:

        print(
            "OPEN INTEREST ERROR:",
            symbol,
            e
        )

        return {
            "oi": 0.0,
            "oi_change": 0.0,
            "oi_momentum": 0.0
        }