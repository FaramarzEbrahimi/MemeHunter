# ============================================================
# MEMEHUNTER V9
# SMART MONEY ENGINE TEST
#
# Standalone Test
# ============================================================

import os
import sys


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(BASE_DIR)



from scanners_v75.smart_money_engine import (
    analyze_smart_money
)


from api.binance_client import get




def get_test_klines(
        symbol,
        interval="5m",
        limit=100
):

    try:

        data = get(

            "/fapi/v1/klines",

            params={

                "symbol": symbol,

                "interval": interval,

                "limit": limit

            },

            timeout=10

        )


        return data



    except Exception as e:


        print(
            "KLINE ERROR:",
            e
        )

        return []






def print_section(title, data):

    print()

    print("-"*40)

    print(title)

    print("-"*40)

    print(data)






def run_test(symbol):


    print()

    print("="*60)

    print(
        "TESTING:",
        symbol
    )

    print("="*60)



    klines = get_test_klines(

        symbol

    )


    if not klines:

        print(
            "NO DATA"
        )

        return



    result = analyze_smart_money(

        symbol=symbol,

        interval="5m",

        limit=100,

        klines=klines

    )



    if "error" in result:

        print(
            result
        )

        return



    print_section(

        "STRUCTURE",

        result.get(
            "structure"
        )

    )


    print_section(

        "LIQUIDITY",

        result.get(
            "liquidity"
        )

    )


    print_section(

        "SWEEP",

        result.get(
            "sweep"
        )

    )


    print_section(

        "ORDER BLOCK",

        result.get(
            "order_block"
        )

    )


    print_section(

        "FVG",

        result.get(
            "fvg"
        )

    )




if __name__ == "__main__":


    symbols = [

        "BTCUSDT",

        "ETHUSDT",

        "DOGEUSDT",

        "PEPEUSDT"

    ]


    for symbol in symbols:

        run_test(symbol)