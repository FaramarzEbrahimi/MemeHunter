# ============================================================
# MEMEHUNTER AI V2
# MARKET SCANNER
# DEV MODE SUPPORT
# ============================================================


import requests


from config import (
    BINANCE_FUTURES_URL,
    DEV_MODE,
    TEST_SYMBOLS
)





def get_all_symbols():


    url = (

        BINANCE_FUTURES_URL

        +

        "/fapi/v1/ticker/24hr"

    )


    try:


        data = requests.get(

            url,

            timeout=20

        ).json()



        symbols = []



        for item in data:


            symbol = item["symbol"]



            if symbol.endswith("USDT"):


                symbols.append(

                    {

                    "symbol": symbol,


                    "change": float(

                        item["priceChangePercent"]

                    ),


                    "volume": float(

                        item["quoteVolume"]

                    )

                    }

                )



        return symbols



    except Exception as e:


        print(

            "SYMBOL ERROR:",

            e

        )


        return []








def scan_market():



    print()

    print(

        "🔥 MEMEHUNTER MARKET SCANNER"

    )

    print(

        "=" * 55

    )




    if DEV_MODE:


        symbols = [

            {

            "symbol": s,

            "change": 0,

            "volume": 0

            }

            for s in TEST_SYMBOLS

        ]



    else:


        symbols = get_all_symbols()





    print(

        "Analyzing:",

        len(symbols),

        "symbols"

    )



    return symbols