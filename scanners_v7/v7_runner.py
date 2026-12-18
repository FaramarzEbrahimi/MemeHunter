# ============================================================
# MEMEHUNTER V7
# V7 RUNNER
# CONNECT ALL ENGINES
# ============================================================


from scanners_v7.reversal_engine import (
    calculate_reversal_score
)


from scanners_v7.liquidity_engine import (
    calculate_liquidity_score
)


from scanners_v7.derivatives_engine import (
    calculate_derivatives_score
)


from scanners_v7.technical_engine import (
    calculate_technical_score
)


from scanners_v7.final_engine import (
    generate_final_signal
)




def run_v7_analysis(
    symbol,
    momentum,
    market_data,
    indicators,
    price=None,
    atr=None
):


    # ==========================================
    # 1 - REVERSAL 50%
    # ==========================================

    reversal = calculate_reversal_score(
        momentum
    )



    # ==========================================
    # 2 - LIQUIDITY 35%
    # ==========================================

    liquidity = calculate_liquidity_score(
        momentum
    )



    # ==========================================
    # 3 - DERIVATIVES 10%
    # ==========================================

    derivatives = calculate_derivatives_score(
        market_data
    )



    # ==========================================
    # 4 - TECHNICAL 5%
    # ==========================================

    technical = calculate_technical_score(
        indicators
    )



    # ==========================================
    # FINAL
    # ==========================================


    result = generate_final_signal(

        symbol,

        reversal,

        liquidity,

        derivatives,

        technical,

        price,

        atr

    )


    return result