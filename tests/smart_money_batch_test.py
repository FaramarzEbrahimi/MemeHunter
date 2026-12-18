# ============================================================
# MEMEHUNTER V8.9
# SMART MONEY BATCH TEST
#
# Validation on Futures Symbols
# Does NOT affect main engine
# ============================================================


import sys
import os


ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(ROOT)



from scanners_v75.smart_money_engine import analyze_smart_money


from scanners_v75.smart_money_filter import (
    analyze_smart_money_filter
)



SYMBOLS = [

    "DOGEUSDT",
    "PEPEUSDT",
    "WIFUSDT",
    "BONKUSDT",
    "1000SHIBUSDT",
    "1000FLOKIUSDT",
    "ENAUSDT",
    "TIAUSDT",
    "ARBUSDT",
    "OPUSDT"

]



def run_symbol(symbol):


    print()
    print("="*60)
    print("TESTING:", symbol)
    print("="*60)



    try:


        smart_money = analyze_smart_money(

            symbol=symbol,

            interval="5m",

            limit=100

        )



        if "error" in smart_money:

            print(
                "ERROR:",
                smart_money["error"]
            )

            return None



        result = analyze_smart_money_filter(


            smart_money.get(
                "structure",
                {}
            ),


            smart_money.get(
                "sweep",
                {}
            ),


            smart_money.get(
                "order_block",
                {}
            ),


            smart_money.get(
                "fvg",
                {}
            )

        )



        print(
            "SCORE:",
            result["smart_money_score"]
        )


        print(
            "DIRECTION:",
            result["direction"]
        )


        print(
            "QUALITY:",
            result["quality"]
        )


        print(
            "CONFLICT:",
            result["conflict"]
        )


        print(
            "SIGNALS:"
        )


        for s in result["signals"]:

            print(
                "-",
                s
            )



        return result



    except Exception as e:


        print(
            "FAILED:",
            e
        )


        return None





def main():


    stats = {


        "HIGH":0,

        "MEDIUM":0,

        "LOW":0,

        "CONFLICT":0

    }



    print()
    print("="*60)
    print("SMART MONEY BATCH TEST")
    print("="*60)



    for symbol in SYMBOLS:


        result = run_symbol(symbol)



        if not result:

            continue



        stats[
            result["quality"]
        ] += 1



        if result["conflict"]:

            stats["CONFLICT"] += 1



    print()

    print("="*60)

    print("SUMMARY")

    print("="*60)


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


    print(
        "CONFLICT:",
        stats["CONFLICT"]
    )


    print("="*60)




if __name__ == "__main__":

    main()