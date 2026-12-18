import sys
import os


ROOT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(
    0,
    ROOT_DIR
)


from scanners_v75.ai.ai_manager import AIManager



manager = AIManager()



signal = {

    "symbol": "DOGEUSDT",

    "direction": "LONG",

    "hunter_score": 87,

    "confidence": 82,

    "market_structure": "Bullish",

    "smart_money": "BOS + Liquidity Sweep confirmed",

    "funding": "Positive",

    "open_interest": "Increasing",

    "volume": "High",

    "reason": "Strong Smart Money setup"

}



result = manager.review_signal(
    signal
)


print("\n========== AI REVIEW ==========")

print(
    result.to_dict()
)

print("===============================")