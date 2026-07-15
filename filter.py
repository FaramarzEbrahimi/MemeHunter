# ============================================================
# MEMEHUNTER AI V2
# SIGNAL QUALITY FILTER
# ============================================================


# ------------------------------------------------------------
# Signal Quality
# ------------------------------------------------------------

def signal_quality(score):


    if score >= 85:

        return "STRONG SETUP"


    elif score >= 70:

        return "TRADE READY"


    elif score >= 50:

        return "WATCHLIST"


    else:

        return "IGNORE"





# ------------------------------------------------------------
# Filter Final Signals
# ------------------------------------------------------------

def filter_signals(results):


    filtered = []



    for item in results:


        score = item["final"]["score"]



        # حذف سیگنال های ضعیف

        if score < 50:

            continue




        item["final"]["quality"] = signal_quality(

            score

        )


        filtered.append(item)





    # قوی ترین ها اول

    filtered.sort(

        key=lambda x:

        x["final"]["score"],

        reverse=True

    )



    return filtered