# ============================================================
# MEMEHUNTER V8.9
# SMART MONEY INTEGRATION TEST V2
#
# FILE:
# tests/smart_money_integration_test.py
#
# PURPOSE:
# Validate Smart Money Engine + Adapter + Filter
#
# SAFE PATCH
# FIX:
# - Binance symbol corruption bug
# - Wrong dict passed as symbol
#
# NO ARCHITECTURE CHANGE
# ============================================================


import sys
import os


sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)


from api.binance_client import get_klines


from scanners_v75.smart_money_engine import (
    analyze_smart_money
)


from scanners_v75.smart_money_adapter import (
    smart_money_to_vote
)


from scanners_v75.smart_money_filter import (
    evaluate_structure
)



# ============================================================
# TEST SYMBOLS
# ============================================================


SYMBOLS = [

    "BTCUSDT",
    "ETHUSDT",
    "DOGEUSDT"

]


INTERVAL = "5m"



# ============================================================
# MAIN TEST
# ============================================================


def run_test(symbol):


    print("\n")
    print("=" * 60)
    print(
        f"TESTING: {symbol}"
    )
    print("=" * 60)



    # --------------------------------------------------------
    # SAFE BINANCE REQUEST
    # --------------------------------------------------------

    try:

        klines = get_klines(

            symbol=symbol,

            interval=INTERVAL,

            limit=100

        )


    except Exception as e:


        print(
            "BINANCE ERROR:",
            e
        )


        return



    if not klines:


        print(
            "NO KLINES DATA"
        )

        return



    # --------------------------------------------------------
    # SMART MONEY ANALYSIS
    # --------------------------------------------------------


    try:


        smart_money = analyze_smart_money(

            klines

        )


    except Exception as e:


        print(
            "SMART MONEY ERROR:",
            e
        )

        return



    if not isinstance(
        smart_money,
        dict
    ):


        print(
            "INVALID SMART MONEY RESULT"
        )

        return



    # Add metadata safely

    smart_money["symbol"] = symbol

    smart_money["interval"] = INTERVAL



    # --------------------------------------------------------
    # FILTER
    # --------------------------------------------------------


    try:


        filter_result = evaluate_structure(

            smart_money

        )


    except Exception as e:


        print(
            "FILTER ERROR:",
            e
        )


        filter_result = {}



    # --------------------------------------------------------
    # ADAPTER
    # --------------------------------------------------------


    try:


        vote = smart_money_to_vote(

            smart_money,

            filter_result

        )


    except Exception as e:


        print(
            "ADAPTER ERROR:",
            e
        )


        vote = {}



    # --------------------------------------------------------
    # OUTPUT
    # --------------------------------------------------------


    print("\n")
    print(
        "SMART MONEY VOTE"
    )

    print(
        "=" * 60
    )


    if vote:


        print(
            "MODULE:",
            vote.get(
                "module"
            )
        )


        print(
            "DIRECTION:",
            vote.get(
                "direction"
            )
        )


        print(
            "CONFIDENCE:",
            vote.get(
                "confidence"
            )
        )


        print(
            "STRENGTH:",
            vote.get(
                "strength"
            )
        )


        print(
            "REASONS:"
        )


        for r in vote.get(
            "reasons",
            []
        ):

            print(
                "-",
                r
            )


    else:


        print(
            "NO VOTE"
        )



    print("\n")
    print(
        "SMART MONEY FILTER RESULT"
    )

    print(
        "=" * 60
    )


    print(
        filter_result
    )



# ============================================================
# RUN
# ============================================================


if __name__ == "__main__":


    for symbol in SYMBOLS:


        run_test(
            symbol
        )