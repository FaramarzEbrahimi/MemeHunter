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


from v75_pipeline import run_v75_pipeline



result = run_v75_pipeline(

    symbol="DOGEUSDT",

    price=0.15,

    atr=0.002,

    change_24h=5,

    change_15m=2,

    change_5m=1,

    change_1m=0.5,

    oi_change=3,

    oi_momentum=2,

    volume_ratio=2,

    acceleration=1,

    funding=0.01

)



print("\n========== PIPELINE RESULT ==========")


print(
    "SYMBOL:",
    result.get("symbol")
)


print(
    "\nDECISION:"
)

print(
    result.get("decision")
)


print(
    "\nHUNTER:"
)

print(
    result.get("hunter")
)


print(
    "\nAI REVIEW:"
)

print(
    result.get("ai_review")
)


print(
    "\n===================================="
)