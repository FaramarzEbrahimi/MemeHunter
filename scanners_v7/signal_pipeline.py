# ============================================================
# MEMEHUNTER V7
# SIGNAL PIPELINE
#
# Connect All Engines
# ============================================================


from scanners_v7.momentum_engine import calculate_momentum
from scanners_v7.reversal_engine import calculate_reversal_score
from scanners_v7.liquidity_engine import calculate_liquidity_score
from scanners_v7.derivatives_engine import calculate_derivatives_score
from scanners_v7.final_engine import calculate_final_signal
from scanners_v7.entry_engine import calculate_entry_plan



def run_signal_pipeline(
        symbol,
        price,
        market_data,
        derivatives_data
):


    print("\n")
    print("="*60)
    print(symbol)
    print("="*60)



    # ==========================================
    # MOMENTUM
    # ==========================================

    momentum = calculate_momentum(
        market_data
    )


    print("\nMOMENTUM")
    print(momentum)



    # ==========================================
    # REVERSAL
    # ==========================================

    reversal = calculate_reversal_score(
        momentum
    )


    print("\nREVERSAL")
    print(reversal)



    # ==========================================
    # LIQUIDITY
    # ==========================================

    liquidity = calculate_liquidity_score(
        momentum
    )


    print("\nLIQUIDITY")
    print(liquidity)



    # ==========================================
    # DERIVATIVES
    # ==========================================

    derivatives = calculate_derivatives_score(
        derivatives_data
    )


    print("\nDERIVATIVES")
    print(derivatives)



    # ==========================================
    # FINAL SIGNAL
    # ==========================================


    signal = calculate_final_signal(

        symbol,

        momentum,

        reversal,

        liquidity,

        derivatives

    )


    print("\nFINAL SIGNAL")
    print(signal)



    # ==========================================
    # ENTRY PLAN
    # ==========================================


    if signal["side"] != "NONE":


        plan = calculate_entry_plan(

            price,

            signal["side"],

            signal["score"]

        )


        signal["trade_plan"] = plan



    return signal