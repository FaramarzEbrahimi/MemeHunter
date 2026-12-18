# ============================================================
# MEMEHUNTER AI V2
# STRATEGY ENGINE V8
# WITH MARKET CONTEXT
# ============================================================


from probability import (
    calculate_probability,
    get_signal
)


from context import (
    analyze_market_context
)



# ============================================================
# Analyze Symbol
# ============================================================


def analyze_symbol(
    symbol,
    indicators,
    market_data=None,
    df=None
):


    # --------------------------------------------------------
    # Market Context Analysis
    # --------------------------------------------------------

    if df is not None:


        context = analyze_market_context(
            df
        )


        indicators["pump_score"] = context.get(
            "pump_score",
            0
        )


        indicators["dump_score"] = context.get(
            "dump_score",
            0
        )


        indicators["context_reasons"] = context.get(
            "reasons",
            []
        )



    # --------------------------------------------------------
    # Probability Calculation
    # --------------------------------------------------------


    probability = calculate_probability(

        indicators,

        market_data

    )



    signal = get_signal(
        probability
    )



    result = {


        "symbol": symbol,


        "signal": signal,


        "long_probability":
            probability["long_probability"],


        "short_probability":
            probability["short_probability"],



        "long_reasons":
            probability["long_reasons"],



        "short_reasons":
            probability["short_reasons"],


    }



    return result





# ============================================================
# Trade Plan
# ============================================================


def create_trade_plan(signal_data):


    signal = signal_data["signal"]



    if signal == "LONG":


        return {


            "side": "LONG",


            "entry": "CURRENT PRICE",


            "stop_loss": "-2%",


            "take_profit_1": "+3%",


            "take_profit_2": "+5%"


        }




    elif signal == "SHORT":


        return {


            "side": "SHORT",


            "entry": "CURRENT PRICE",


            "stop_loss": "+2%",


            "take_profit_1": "-3%",


            "take_profit_2": "-5%"


        }



    return None





# ============================================================
# Display Signal
# ============================================================


def print_signal(signal_data):


    print("\n🔥 MEMEHUNTER SIGNAL")

    print("-" * 50)



    print(
        "SYMBOL:",
        signal_data["symbol"]
    )


    print(
        "SIDE:",
        signal_data["signal"]
    )



    print(
        "LONG:",
        signal_data["long_probability"],
        "%"
    )



    print(
        "SHORT:",
        signal_data["short_probability"],
        "%"
    )



    if signal_data["signal"] == "LONG":


        print(
            "REASONS:",
            signal_data["long_reasons"]
        )



    elif signal_data["signal"] == "SHORT":


        print(
            "REASONS:",
            signal_data["short_reasons"]
        )