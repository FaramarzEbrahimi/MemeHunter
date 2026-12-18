# ============================================================
# MemeHunter V7.5
# Engine Integration Test
# ============================================================

import sys
import os


# Add project root
ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(
    0,
    ROOT
)



from scanners_v75.market_structure_engine import (
    calculate_market_structure
)


from scanners_v75.derivatives_engine import (
    calculate_derivatives_score
)


from scanners_v75.hunter_score import (
    calculate_hunter_score
)



SYMBOL = "ERAUSDT"



def run():

    print("\n")
    print("="*60)
    print("MEMEHUNTER V7.5 ENGINE TEST")
    print("="*60)



    momentum = {


        "24h": 51.6,

        "15m": -0.95,

        "5m": -0.17,

        "1m": -0.05

    }



    data = {

        "symbol": SYMBOL,

        "oi": 69000000,

        "funding": -0.0097,

        "volume": {

            "volume_ratio":0.43

        },

        "momentum": momentum

    }



    print("\nSTEP 1 - MARKET STRUCTURE")


    structure = calculate_market_structure(

        momentum["24h"],

        momentum["15m"],

        momentum["5m"],

        momentum["1m"]

    )


    print(structure)



    print("\nSTEP 2 - DERIVATIVES")


    derivatives = calculate_derivatives_score(

        data["oi"],

        data["oi"],

        0,

        data["volume"]["volume_ratio"],

        data["funding"]

    )


    print(derivatives)



    print("\nSTEP 3 - HUNTER SCORE")


    result = calculate_hunter_score(

        structure,

        derivatives

    )


    print(result)



    print("\n")
    print("="*60)
    print("TEST COMPLETED")
    print("="*60)



if __name__ == "__main__":

    run()