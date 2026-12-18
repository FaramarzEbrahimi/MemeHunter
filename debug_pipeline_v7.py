from scanners_v7.signal_pipeline import run_signal_pipeline



result = run_signal_pipeline(

    "AKEUSDT",

    0.125,


    {
        "24h":57,
        "1h":-0.2,
        "15m":-0.8,
        "5m":-0.8
    },


    {
        "oi_change":8,
        "funding":0.0011,
        "price_change_24h":57
    }

)


print("\n🔥 FINAL RESULT")
print(result)