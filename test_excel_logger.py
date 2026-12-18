from api.excel_logger import save_signal


test_signal = {

    "time": "2026-08-06 22:50:00",

    "symbol": "TESTUSDT",

    "direction": "LONG",

    "level": "STRONG",

    "score": 82.5,

    "confidence": 78.5,


    "market_score": 45,

    "derivatives_score": 18,

    "exhaustion_score": 19,


    "entry_zone": {

        "low": 1.10,

        "high": 1.15

    },


    "stop_loss": 1.05,

    "tp1": 1.25,

    "tp2": 1.35,


    "reasons": [

        "SMART_MONEY_CONFIRMED",

        "BOS_CONFIRMED",

        "ORDER_BLOCK"

    ]

}



result = save_signal(test_signal)


print("LOGGER RESULT:", result)