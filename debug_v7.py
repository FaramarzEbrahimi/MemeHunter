# ============================================================
# MEMEHUNTER V7.1 CORE DEBUG
# ============================================================

from api.top_movers import get_candidates

from api.binance import get_derivatives_data

from api.oi_history import get_oi_change_data

from scanners_v7.momentum_engine import calculate_momentum

from scanners_v7.reversal_engine import calculate_reversal

from scanners_v7.liquidity_engine import calculate_liquidity

from scanners_v7.derivatives_engine import calculate_derivatives_score


print("""
🔥 MEMEHUNTER V7.1 CORE DEBUG
============================================================
""")


# ------------------------------------------------------------
# GET MARKET CANDIDATES
# ------------------------------------------------------------

candidates = get_candidates()


print("\n🔥 BINANCE FUTURES V7 SCANNER")
print("=======================================================")

print("Candidates:", len(candidates))


# ------------------------------------------------------------
# DEBUG LOOP
# ------------------------------------------------------------


for item in candidates[:10]:

    try:

        # FIX DICT ISSUE
        if isinstance(item, dict):

            symbol = item.get("symbol")

        else:

            symbol = item


        print("\n")
        print("="*60)
        print(symbol)
        print("="*60)



        # ==========================
        # MOMENTUM
        # ==========================

        momentum = calculate_momentum(symbol)


        print("\nMOMENTUM")
        print("--------------------------------")
        print(momentum)



        # ==========================
        # REVERSAL
        # ==========================

        reversal = calculate_reversal(
            symbol,
            momentum
        )


        print("\nREVERSAL SCORE")
        print("--------------------------------")

        print(
            "LONG:",
            reversal["long_score"],
            "/50"
        )

        print(
            "SHORT:",
            reversal["short_score"],
            "/50"
        )

        print(
            "LONG REASONS:",
            reversal["long_reasons"]
        )

        print(
            "SHORT REASONS:",
            reversal["short_reasons"]
        )



        # ==========================
        # LIQUIDITY
        # ==========================


        liquidity = calculate_liquidity(
            symbol,
            momentum
        )


        print("\nLIQUIDITY SCORE")
        print("--------------------------------")

        print(
            "LONG:",
            liquidity["long_score"],
            "/35"
        )

        print(
            "SHORT:",
            liquidity["short_score"],
            "/35"
        )

        print(
            "LONG REASONS:",
            liquidity["long_reasons"]
        )

        print(
            "SHORT REASONS:",
            liquidity["short_reasons"]
        )



        # ==========================
        # DERIVATIVES
        # ==========================


        derivatives = get_derivatives_data(symbol)


        oi_data = get_oi_change_data(
            symbol,
            derivatives["oi"]
        )


        derivative_input={

            "oi_change":
            oi_data["oi_change"],

            "funding":
            derivatives["funding"],

            "price_change_24h":
            momentum["24h"]

        }


        dscore = calculate_derivatives_score(
            derivative_input
        )


        print("\nDERIVATIVES SCORE")
        print("--------------------------------")


        print(
            "LONG:",
            dscore["long_score"],
            "/30"
        )


        print(
            "SHORT:",
            dscore["short_score"],
            "/30"
        )


        print(
            "LONG REASONS:",
            dscore["long_reasons"]
        )


        print(
            "SHORT REASONS:",
            dscore["short_reasons"]
        )



        # ==========================
        # FINAL SCORE
        # ==========================


        long_total = (

            reversal["long_score"]

            +
            liquidity["long_score"]

            +
            dscore["long_score"]

        )


        short_total = (

            reversal["short_score"]

            +
            liquidity["short_score"]

            +
            dscore["short_score"]

        )



        print("\n🔥 FINAL CORE SCORE")
        print("--------------------------------")


        print(
            "LONG:",
            long_total,
            "/115"
        )


        print(
            "SHORT:",
            short_total,
            "/115"
        )



    except Exception as e:

        print(
            "ERROR:",
            symbol,
            e
        )



print("""
============================================================
🔥 DEBUG V7.1 FINISHED
============================================================
""")