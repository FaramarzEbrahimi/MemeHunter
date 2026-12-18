# ============================================================
# MEMEHUNTER V8.9
# SMART MONEY TOP 100 TEST
#
# Real Top Movers Source
#
# Flow:
#
# Binance Futures Top Movers
#          |
#          |
#     100 Symbols
#          |
#          |
# Smart Money Engine
#          |
#          |
# Smart Money Adapter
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



from api.top_movers import (
    get_candidates
)


from scanners_v75.smart_money_engine import (
    analyze_smart_money
)


from scanners_v75.smart_money_adapter import (
    get_smart_money_vote
)





def print_result(
    symbol,
    vote
):

    print()

    print("="*60)

    print(
        symbol
    )

    print("="*60)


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
        "CONFLICT:",
        vote.get(
            "conflict"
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





def run_test():


    print()

    print("="*60)

    print(
        "SMART MONEY TOP MOVERS TEST"
    )

    print("="*60)



    candidates = get_candidates()



    if not candidates:

        print(
            "NO CANDIDATES"
        )

        return



    symbols = []


    for item in candidates:


        if isinstance(
            item,
            dict
        ):

            symbol = item.get(
                "symbol"
            )

        else:

            symbol = item



        if symbol:

            symbols.append(
                symbol
            )



    # حذف تکراری‌ها

    symbols = list(
        dict.fromkeys(
            symbols
        )
    )



    print()

    print(
        "TOTAL SYMBOLS:",
        len(symbols)
    )



    stats = {

        "LONG":0,

        "SHORT":0,

        "NEUTRAL":0,

        "HIGH":0,

        "MEDIUM":0,

        "LOW":0,

        "CONFLICT":0

    }
    for symbol in symbols:


        try:


            smart_money = analyze_smart_money(

                symbol=symbol,

                interval="5m",

                limit=100

            )



            if not smart_money:


                continue




            vote = get_smart_money_vote(

                smart_money

            )



            print_result(

                symbol,

                vote

            )



            direction = vote.get(

                "direction",

                "NEUTRAL"

            )


            confidence = vote.get(

                "confidence",

                0

            )


            conflict = vote.get(

                "conflict",

                False

            )



            stats[direction] += 1



            if conflict:

                stats["CONFLICT"] += 1




            if confidence >= 70:

                stats["HIGH"] += 1


            elif confidence >= 40:

                stats["MEDIUM"] += 1


            else:

                stats["LOW"] += 1




        except Exception as e:


            print()

            print(

                "ERROR:",

                symbol,

                e

            )





    print()

    print("="*60)

    print(

        "SUMMARY"

    )

    print("="*60)



    print(

        "LONG:",

        stats["LONG"]

    )


    print(

        "SHORT:",

        stats["SHORT"]

    )


    print(

        "NEUTRAL:",

        stats["NEUTRAL"]

    )



    print()



    print(

        "HIGH:",

        stats["HIGH"]

    )


    print(

        "MEDIUM:",

        stats["MEDIUM"]

    )


    print(

        "LOW:",

        stats["LOW"]

    )


    print()



    print(

        "CONFLICT:",

        stats["CONFLICT"]

    )



    print("="*60)






if __name__ == "__main__":


    run_test()