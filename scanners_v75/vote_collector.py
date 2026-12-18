# ============================================================
# MEMEHUNTER V8.9
# VOTE COLLECTOR
#
# FINAL SMART MONEY COMPATIBILITY
#
# Pipeline:
#
# Market Votes
# Derivatives Votes
# Smart Money Vote
#        |
# Decision Engine
#
# RULES:
# - NO strategy change
# - NO Hunter Score change
# - Smart Money = confirmation layer
# ============================================================


import os
import sys



# ============================================================
# PROJECT ROOT
# ============================================================


ROOT = os.path.dirname(

    os.path.dirname(

        os.path.abspath(__file__)

    )

)


if ROOT not in sys.path:

    sys.path.insert(
        0,
        ROOT
    )





# ============================================================
# SMART MONEY
# ============================================================


from scanners_v75.smart_money_adapter import (

    get_smart_money_vote

)





# ============================================================
# SAFE NORMALIZER
# ============================================================


def normalize_vote(vote):


    if not isinstance(
        vote,
        dict
    ):

        return {


            "module":

                "UNKNOWN",


            "direction":

                "NEUTRAL",


            "confidence":

                0,


            "strength":

                0,


            "weight":

                1,


            "reasons":

                []

        }



    vote.setdefault(
        "direction",
        "NEUTRAL"
    )


    vote.setdefault(
        "confidence",
        0
    )


    vote.setdefault(
        "strength",
        0
    )


    vote.setdefault(
        "weight",
        1
    )


    vote.setdefault(
        "reasons",
        []
    )


    return vote





# ============================================================
# COLLECT VOTES
# ============================================================


def collect_votes(

        symbol,

        market_data=None,

        derivatives_data=None

):


    votes=[]




    # ========================================================
    # SMART MONEY
    # ========================================================


    try:


        smart_vote=get_smart_money_vote(

            symbol

        )


        smart_vote=normalize_vote(

            smart_vote

        )


        votes.append(

            smart_vote

        )



    except Exception as e:


        votes.append(


            {


                "module":

                    "SMART_MONEY",


                "direction":

                    "NEUTRAL",


                "confidence":

                    0,


                "strength":

                    0,


                "weight":

                    1,


                "reasons":

                    [

                        "SMART_MONEY_ERROR"

                    ],


                "error":

                    str(e)

            }


        )





    # ========================================================
    # EXISTING MODULES PLACEHOLDER
    #
    # DO NOT CHANGE
    #
    # Existing V8 voting modules remain untouched
    #
    # ========================================================



    if isinstance(

        market_data,

        dict

    ):


        pass





    if isinstance(

        derivatives_data,

        dict

    ):


        pass





    return votes





# ============================================================
# TEST
# ============================================================


TEST_SYMBOLS=[

    "BTCUSDT",

    "ETHUSDT",

    "SOLUSDT"

]





def main():


    print()

    print("="*60)

    print(

        "MEMEHUNTER V8.9 VOTE COLLECTOR TEST"

    )

    print("="*60)




    for symbol in TEST_SYMBOLS:


        print()

        print(

            "SYMBOL:",

            symbol

        )


        result=collect_votes(

            symbol

        )


        for vote in result:

            print(vote)





if __name__=="__main__":


    main()
