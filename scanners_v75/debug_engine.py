# ============================================================
# MemeHunter V7.5
# Debug Engine
# ============================================================

"""
Debug only.
Shows real data entering V7.5 pipeline.
No scoring.
"""


def print_debug(
        symbol,
        data,
        market,
        derivatives,
        scores
):


    print()

    print("=" * 50)

    print(symbol)

    print("=" * 50)


    print()

    print("MARKET DATA")

    print("-" * 30)


    print(
        "24H:",
        market.get("24h", 0)
    )


    print(
        "15M:",
        market.get("15m", 0)
    )


    print(
        "5M:",
        market.get("5m", 0)
    )


    print(
        "1M:",
        market.get("1m", 0)
    )



    print()

    print("DERIVATIVES")

    print("-" * 30)


    print(
        "OI:",
        data.get("oi_change", 0)
    )


    print(
        "Volume:",
        data.get("volume", {})
    )


    print(
        "Funding:",
        data.get("funding", 0)
    )



    print()

    print("DERIVATIVE SCORE")

    print("-" * 30)


    print(
        derivatives
    )



    print()

    print("FINAL SCORE")

    print("-" * 30)


    print(
        scores
    )


    print("=" * 50)
