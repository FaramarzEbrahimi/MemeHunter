# ============================================================
# MEMEHUNTER V8.9
# SMART MONEY PIPELINE TEST
#
# Full Flow Test:
#
# Market Structure
#        +
# Derivatives
#        +
# Smart Money
#        |
# Decision Engine
#        |
# Final Signal
#
# ============================================================


import sys
import os


ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(ROOT)



from v75_pipeline import run_v75_pipeline



def print_result(result):


    print()

    print("=" * 60)

    print("FINAL PIPELINE RESULT")

    print("=" * 60)



    decision = result.get(
        "decision",
        {}
    )


    hunter = result.get(
        "hunter",
        {}
    )



    print(
        "DIRECTION:",
        decision.get(
            "direction",
            "NONE"
        )
    )


    print(
        "CONFIDENCE:",
        decision.get(
            "confidence",
            0
        )
    )


    print(
        "SIGNAL LEVEL:",
        decision.get(
            "signal_level",
            "NONE"
        )
    )


    print()


    print(
        "HUNTER SCORE:",
        hunter.get(
            "total_score",
            0
        )
    )


    print()


    print(
        "VOTES:"
    )


    for vote in result.get(
        "votes",
        []
    ):

        print(
            "-",
            vote
        )


    print("=" * 60)




def run_test(symbol):


    print()

    print("=" * 60)

    print(
        "TESTING:",
        symbol
    )

    print("=" * 60)



    result = run_v75_pipeline(


        symbol=symbol,


        price=1,


        atr=0.01,


        change_24h=2,


        change_15m=0.5,


        change_5m=0.3,


        change_1m=0.1,


        oi_change=3,


        oi_momentum=2,


        volume_ratio=1.5,


        acceleration=1,


        funding=0.01


    )


    print_result(
        result
    )





if __name__ == "__main__":


    symbols = [

        "BTCUSDT",

        "ETHUSDT",

        "DOGEUSDT",

        "1000SHIBUSDT",

        "ARBUSDT"

    ]


    for symbol in symbols:

        run_test(
            symbol
        )