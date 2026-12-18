import sys
import os


ROOT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(0, ROOT_DIR)


from scanners_v75.ai_signal_adapter import build_ai_signal



result = build_ai_signal(

    "DOGEUSDT",

    {
        "total_score":87,
        "market_score":60,
        "derivatives_score":27
    },

    {
        "direction":"LONG",
        "confidence":82,
        "signal_level":"STRONG"
    },

    {
        "direction":"LONG",
        "confidence":85,
        "reasons":[
            "BOS",
            "Liquidity Sweep"
        ]
    }

)


print(result)