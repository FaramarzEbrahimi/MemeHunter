# ============================================================
# MEMEHUNTER V8.9
# KLINES API
#
# Connection Layer V4.1
#
# FEATURES:
# - Binance Futures Klines
# - Start / End Time Support
# - Backtest Safe
# - Strict post-entry candle alignment
# - Look Ahead Bias Protection
# - Backward Compatible
# ============================================================


from api.binance_client import get

from datetime import datetime, timezone


# ============================================================
# GET KLINES
# ============================================================

def get_klines(
        symbol,
        interval,
        limit=200,
        start_time=None,
        end_time=None
):

    params = {

        "symbol": symbol,

        "interval": interval,

        "limit": limit

    }

    # ---------------------------------
    # TIME FILTERS
    # ---------------------------------

    if start_time is not None:

        params["startTime"] = int(
            start_time
        )

    if end_time is not None:

        params["endTime"] = int(
            end_time
        )

    try:

        data = get(

            "/fapi/v1/klines",

            params=params,

            timeout=10

        )

        if not isinstance(data, list):

            return []

        return data

    except Exception as e:

        print(

            f"KLINE ERROR: {symbol} {interval}",

            e

        )

        return []


# ============================================================
# INTERVAL TO MILLISECONDS
# ============================================================

def interval_to_ms(interval):

    mapping = {

        "1m": 60 * 1000,

        "3m": 3 * 60 * 1000,

        "5m": 5 * 60 * 1000,

        "15m": 15 * 60 * 1000,

        "30m": 30 * 60 * 1000,

        "1h": 60 * 60 * 1000,

        "2h": 2 * 60 * 60 * 1000,

        "4h": 4 * 60 * 60 * 1000,

        "6h": 6 * 60 * 60 * 1000,

        "8h": 8 * 60 * 60 * 1000,

        "12h": 12 * 60 * 60 * 1000,

        "1d": 24 * 60 * 60 * 1000

    }

    return mapping.get(interval)


# ============================================================
# ENTRY TIME TO UTC MILLISECONDS
# ============================================================

def entry_time_to_ms(entry_time):

    """
    Convert entry_time to Unix milliseconds.

    Supported:
        - datetime
        - Unix milliseconds
        - Unix seconds
    """

    if isinstance(entry_time, datetime):

        # ---------------------------------
        # Aware datetime
        # ---------------------------------

        if entry_time.tzinfo is not None:

            return int(

                entry_time.timestamp()

                * 1000

            )

        # ---------------------------------
        # Naive datetime
        #
        # Keep compatibility with existing
        # MemeHunter logger which uses
        # datetime.now().
        #
        # The system local timezone is used
        # for naive timestamps.
        # ---------------------------------

        return int(

            entry_time.astimezone().timestamp()

            * 1000

        )



    value = int(entry_time)

    # ---------------------------------
    # Seconds → milliseconds
    # ---------------------------------

    if value < 10_000_000_000:

        value *= 1000

    return value


# ============================================================
# GET BACKTEST WINDOW
#
# IMPORTANT:
#
# Returns ONLY candles that START AFTER
# the signal candle.
#
# This prevents using OHLC information
# from the candle that was still forming
# when the signal occurred.
#
# Example:
#
# Signal:
#   12:37:23
#
# Signal candle:
#   12:35:00 → 12:40:00
#
# FIRST BACKTEST CANDLE:
#   12:40:00 → 12:45:00
#
# ============================================================

def get_backtest_klines(

        symbol,

        interval,

        entry_time,

        limit=300

):

    """
    Return only candles whose OPEN TIME is
    strictly after the candle containing entry_time.

    This prevents intra-candle look-ahead bias.
    """

    try:

        # ---------------------------------
        # Validate inputs
        # ---------------------------------

        if not symbol:

            return []

        interval_ms = interval_to_ms(
            interval
        )

        if interval_ms is None:

            print(

                "BACKTEST KLINE ERROR:",

                symbol,

                "Unsupported interval:",

                interval

            )

            return []



        entry_ms = entry_time_to_ms(
            entry_time
        )


        # ---------------------------------
        # Determine next safe candle
        # ---------------------------------

        next_candle_open = (

            (

                entry_ms // interval_ms

            )

            + 1

        ) * interval_ms


        # ---------------------------------
        # Request starting from the next
        # complete candle.
        #
        # Small buffer is intentionally
        # avoided here.
        # ---------------------------------

        candles = get_klines(

            symbol,

            interval,

            limit=limit,

            start_time=next_candle_open

        )


        if not candles:

            return []


        # ---------------------------------
        # FINAL CLIENT-SIDE SAFETY FILTER
        #
        # Binance/API behavior should not
        # be blindly trusted.
        # ---------------------------------

        safe_candles = []


        for candle in candles:

            try:

                candle_open = int(
                    candle[0]
                )

            except Exception:

                continue


            if candle_open >= next_candle_open:

                safe_candles.append(
                    candle
                )


        return safe_candles[:limit]


    except Exception as e:

        print(

            "BACKTEST KLINE ERROR:",

            symbol,

            e

        )

        return []