# ============================================================
# MemeHunter V7.5
# Debug Score Engine
# ============================================================


def print_debug_score(
        symbol,
        structure,
        derivatives,
        final
):


    print()

    print("=" * 60)

    print(

        symbol,

        "SCORE DEBUG"

    )

    print("=" * 60)



    print()

    print("MARKET STRUCTURE")

    print("-" * 30)


    for key, value in structure.items():

        print(

            key,

            ":",

            value

        )



    print()

    print("DERIVATIVES")

    print("-" * 30)



    for key, value in derivatives.items():

        print(

            key,

            ":",

            value

        )



    print()

    print("FINAL SCORE")

    print("-" * 30)



    for direction in [

        "long",

        "short"

    ]:


        data = final.get(

            direction,

            {}

        )


        print()

        print(

            direction.upper()

        )


        print(

            "Total:",

            data.get(

                "total",

                0

            )

        )



        print(

            "Details:",

            data.get(

                "details",

                {})

        )


    print("=" * 60)