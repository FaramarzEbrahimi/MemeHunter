# ============================================================
# MEMEHUNTER AI V2
# SIGNAL QUALITY FILTER V2
# CALIBRATION MODE
# ============================================================


def signal_quality(score):


    if score >= 85:

        return "STRONG SETUP"


    elif score >= 70:

        return "TRADE READY"


    elif score >= 50:

        return "WATCHLIST"


    elif score >= 35:

        return "EARLY SETUP"


    else:

        return "LOW"





# ------------------------------------------------------------
# Filter Signals
# ------------------------------------------------------------

def filter_signals(results):


    filtered = []



    for item in results:


        score = item["final"]["score"]



        # Calibration mode

        if score < 35:

            continue




        item["final"]["quality"] = signal_quality(

            score

        )


        filtered.append(item)






    filtered.sort(

        key=lambda x:

        x["final"]["score"],

        reverse=True

    )



    return filtered