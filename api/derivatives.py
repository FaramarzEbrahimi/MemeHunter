# ============================================================
# MemeHunter V7.5
# Derivatives Data Engine
#
# Open Interest
# ============================================================


from api.binance_client import binance_get



BASE_URL = "https://fapi.binance.com"



# ============================================================
# Open Interest
# ============================================================


def get_open_interest(symbol):


    try:


        url = BASE_URL + "/fapi/v1/openInterest"



        params = {


            "symbol":

                symbol


        }



        data = binance_get(

            url,

            params

        )



        if not data:


            return 0



        oi = float(

            data.get(

                "openInterest",

                0

            )

        )



        return oi



    except Exception as e:



        print(

            "OI ERROR:",

            symbol,

            e

        )



        return 0