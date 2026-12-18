# ============================================================
# MEMEHUNTER V7.5
# FUNDING RATE ENGINE
# Connection Layer V2
# ============================================================

from api.binance_client import get


# ============================================================
# GET FUNDING RATE
# ============================================================

def get_funding_rate(symbol):

    try:

        data = get(

            "/fapi/v1/premiumIndex",

            params={

                "symbol": symbol

            },

            timeout=10

        )

        return round(

            float(

                data.get(

                    "lastFundingRate",

                    0

                )

            ),

            8

        )

    except Exception as e:

        print(

            "FUNDING ERROR:",

            symbol,

            e

        )

        return 0.0


# ============================================================
# COMPATIBILITY
# ============================================================

def get_funding(symbol):

    return get_funding_rate(symbol)