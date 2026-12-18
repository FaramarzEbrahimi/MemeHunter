import os
import sys
import pprint

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(ROOT)

from scanners_v75.smart_money_engine import analyze_smart_money
from scanners_v75.smart_money_adapter import smart_money_to_vote


symbols = [

    "BTCUSDT",
    "ETHUSDT",
    "DOGEUSDT",
    "1000SHIBUSDT",
    "ARBUSDT"

]


for symbol in symbols:

    print()
    print("=" * 60)
    print(symbol)
    print("=" * 60)

    sm = analyze_smart_money(

        symbol=symbol,
        interval="5m",
        limit=100

    )

    if sm.get("error"):

        print(sm["error"])
        continue

    vote = smart_money_to_vote(sm)

    pprint.pp(vote)