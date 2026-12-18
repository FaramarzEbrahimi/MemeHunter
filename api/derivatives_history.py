# ============================================================
# MemeHunter V7.5
# Derivatives History Engine
#
# Tracks:
# - Open Interest History
# - Price History
# - Volume History
#
# Used by:
# Derivatives Engine V7.5
# ============================================================


import time


from api.derivatives import (
    get_open_interest
)



# ============================================================
# Memory Cache
# ============================================================


DERIVATIVES_CACHE = {}



# ============================================================
# Save Snapshot
# ============================================================


def save_derivatives_snapshot(
        symbol,
        price,
        volume
):


    oi = get_open_interest(
        symbol
    )


    snapshot = {

        "time": time.time(),

        "price": price,

        "volume": volume,

        "oi": oi

    }



    if symbol not in DERIVATIVES_CACHE:

        DERIVATIVES_CACHE[symbol] = []



    DERIVATIVES_CACHE[symbol].append(
        snapshot
    )



    # نگهداری فقط آخرین 100 رکورد

    if len(
        DERIVATIVES_CACHE[symbol]
    ) > 100:


        DERIVATIVES_CACHE[symbol] = (
            DERIVATIVES_CACHE[symbol][-100:]
        )



    return snapshot




# ============================================================
# Get History
# ============================================================


def get_derivatives_history(
        symbol
):


    return DERIVATIVES_CACHE.get(

        symbol,

        []

    )




# ============================================================
# Calculate Change %
# ============================================================


def calculate_change(
        current,
        previous
):


    if previous == 0:

        return 0



    return round(

        (
            (current - previous)
            /
            previous

        )
        *
        100,

        3

    )





# ============================================================
# OI Change
# ============================================================


def get_oi_change(
        symbol,
        periods=5
):


    history = get_derivatives_history(
        symbol
    )


    if len(history) < periods + 1:

        return 0



    current = history[-1]["oi"]


    previous = history[-periods]["oi"]



    return calculate_change(

        current,

        previous

    )





# ============================================================
# Volume Change
# ============================================================


def get_volume_change(
        symbol,
        periods=5
):


    history = get_derivatives_history(
        symbol
    )


    if len(history) < periods + 1:

        return 0



    current = history[-1]["volume"]


    previous = history[-periods]["volume"]



    return calculate_change(

        current,

        previous

    )





# ============================================================
# Price Change
# ============================================================


def get_price_change(
        symbol,
        periods=5
):


    history = get_derivatives_history(
        symbol
    )


    if len(history) < periods + 1:

        return 0



    current = history[-1]["price"]


    previous = history[-periods]["price"]



    return calculate_change(

        current,

        previous

    )