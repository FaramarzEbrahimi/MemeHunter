# ============================================================
# MEMEHUNTER V7
# AUTO SCANNER ENGINE
#
# TOP 50 GAINERS + TOP 50 LOSERS
# PARALLEL ENGINE
# TELEGRAM ALERT
# SIGNAL MEMORY
# LOGGER SYSTEM
# ============================================================


import time



from api.top_movers import get_candidates


from scanners_v7.parallel_scanner import run_parallel_scan


from scanners_v7.signal_formatter import format_signal_message


from scanners_v7.signal_memory import is_new_signal


from telegram_bot import send_telegram


from logger import (
    log_info,
    log_error,
    log_signal,
    log_telegram
)


from config import MIN_SIGNAL_SCORE





SCAN_INTERVAL = 30 * 60





def print_header():


    print("\n")

    print("=" * 60)

    print("🔥 MEMEHUNTER V7 AUTO SCANNER")

    print("🔥 TOP 50 GAINERS + TOP 50 LOSERS")

    print("🔥 PARALLEL ENGINE")

    print("🔥 TELEGRAM ENABLED")

    print("🔥 LOGGER ENABLED")

    print("=" * 60)





def send_signal_alert(signal):


    try:



        if not is_new_signal(

            signal["symbol"],

            signal["signal"],

            signal["probability"]

        ):


            print(

                "⏭ DUPLICATE SIGNAL:",

                signal["symbol"]

            )


            log_info(

                f"DUPLICATE SKIPPED | {signal['symbol']}"

            )


            return





        message = format_signal_message(

            signal

        )



        result = send_telegram(

            message

        )



        if result:



            print(

                "📩 TELEGRAM SENT:",

                signal["symbol"]

            )


            log_telegram(

                signal["symbol"],

                "SENT"

            )



        else:


            log_telegram(

                signal["symbol"],

                "FAILED"

            )



    except Exception as e:



        print(

            "TELEGRAM ERROR:",

            e

        )


        log_error(

            f"Telegram error {e}"

        )







def run_scan():



    log_info(

        "========== SCAN START =========="

    )


    print_header()





    try:


        candidates = get_candidates()



        log_info(

            f"CANDIDATES | {len(candidates)}"

        )



    except Exception as e:



        log_error(

            f"Candidate error {e}"

        )

        return






    symbols = []



    for item in candidates:


        symbols.append(

            item["symbol"]

        )





    print()

    print(

        "Scanning Symbols:",

        len(symbols)

    )





    results = run_parallel_scan(

        symbols

    )





    strong_signals = []




    for result in results:



        probability = result.get(

            "probability",

            0

        )



        if probability >= MIN_SIGNAL_SCORE:


            strong_signals.append(

                result

            )






    print("\n")

    print("=" * 60)

    print(

        "🔥 STRONG SIGNALS:",

        len(strong_signals)

    )

    print("=" * 60)





    log_info(

        f"STRONG SIGNALS | {len(strong_signals)}"

    )







    for signal in strong_signals:



        print("\n")

        print(

            "🔥",

            signal["symbol"]

        )


        print(

            "SIDE:",

            signal["signal"]

        )


        print(

            "Probability:",

            signal["probability"],

            "%"

        )


        print(

            "Status:",

            signal["level"]

        )



        print(

            "Reasons:"

        )



        for reason in signal["reasons"]:


            print(

                "✔",

                reason

            )



        print(

            "Entry:",

            signal["entry"]

        )


        print(

            "SL:",

            signal["stop_loss"]

        )


        print(

            "TP1:",

            signal["tp1"]

        )


        print(

            "TP2:",

            signal["tp2"]

        )



        log_signal(

            signal

        )



        send_signal_alert(

            signal

        )






def main():


    while True:



        try:


            run_scan()



        except Exception as e:



            print(

                "SCANNER ERROR:",

                e

            )


            log_error(

                f"Scanner error {e}"

            )




        print()


        print(

            "⏳ Next scan in 30 minutes..."

        )



        time.sleep(

            SCAN_INTERVAL

        )






if __name__ == "__main__":


    main()