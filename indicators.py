# ============================================================
# MEMEHUNTER AI V2
# TECHNICAL INDICATORS ENGINE
# ============================================================

import mini_pandas as pd

from config import (
    RSI_PERIOD,
    EMA_FAST,
    EMA_SLOW,
    VOLUME_SPIKE_MULTIPLIER
)


# ------------------------------------------------------------
# RSI
# ------------------------------------------------------------

def calculate_rsi(df, period=RSI_PERIOD):

    delta = df["close"].diff()

    gain = delta.where(
        delta > 0,
        0
    )

    loss = -delta.where(
        delta < 0,
        0
    )


    avg_gain = gain.rolling(
        period
    ).mean()

    avg_loss = loss.rolling(
        period
    ).mean()


    rs = avg_gain / avg_loss

    rsi = 100 - (
        100 / (1 + rs)
    )


    return rsi



# ------------------------------------------------------------
# EMA
# ------------------------------------------------------------

def calculate_ema(df):

    ema_fast = df["close"].ewm(
        span=EMA_FAST,
        adjust=False
    ).mean()


    ema_slow = df["close"].ewm(
        span=EMA_SLOW,
        adjust=False
    ).mean()


    return (
        ema_fast,
        ema_slow
    )



# ------------------------------------------------------------
# Trend Detection
# ------------------------------------------------------------

def detect_ema_trend(df):

    ema_fast, ema_slow = calculate_ema(df)


    current_price = df["close"].iloc[-1]

    fast = ema_fast.iloc[-1]

    slow = ema_slow.iloc[-1]


    if (
        current_price > fast
        and fast > slow
    ):

        return "BULLISH"


    elif (
        current_price < fast
        and fast < slow
    ):

        return "BEARISH"


    return "NEUTRAL"



# ------------------------------------------------------------
# Volume Spike Detection
# ------------------------------------------------------------

def detect_volume_spike(df):

    average_volume = df["volume"].rolling(
        20
    ).mean()


    current_volume = df["volume"].iloc[-1]


    if (
        current_volume
        >
        average_volume.iloc[-1]
        *
        VOLUME_SPIKE_MULTIPLIER
    ):

        return True


    return False



# ------------------------------------------------------------
# Full Indicator Analysis
# ------------------------------------------------------------

def analyze_indicators(df):

    rsi = calculate_rsi(df)

    trend = detect_ema_trend(df)

    volume_spike = detect_volume_spike(df)


    current_rsi = rsi.iloc[-1]


    return {

        "rsi": round(
            float(current_rsi),
            2
        ),

        "ema_trend": trend,

        "volume_spike": volume_spike

    }