# ============================================================
# MEMEHUNTER AI V6.4
# SMART MEME FILTER ENGINE
# SNIPER + WATCHLIST
# ============================================================


def filter_signals(results):


    filtered = []


    for item in results:


        try:


            final = item.get(
                "final",
                {}
            )


            confirmation = item.get(
                "confirmation",
                {}
            )


            probability = final.get(
                "score",
                0
            )


            confirm_score = confirmation.get(
                "score",
                0
            )


            signal = final.get(
                "signal",
                ""
            )


            reasons = final.get(
                "reason",
                []
            )


            market_type = item.get(
                "market_type",
                ""
            )


            change = item.get(
                "change",
                0
            )


            text = " ".join(reasons)



            # =================================================
            # MARKET BONUS
            # =================================================

            bonus = 0



            # SHORT AFTER PUMP

            if signal == "SHORT":


                if market_type == "PUMP":

                    bonus += 10


                if change >= 15:

                    bonus += 10


                if "Long Crowd Overloaded" in text:

                    bonus += 10


                if "OI Falling After Pump" in text:

                    bonus += 10


                if "Pump Exhaustion" in text:

                    bonus += 15




            # LONG AFTER DUMP

            elif signal == "LONG":


                if market_type == "DUMP":

                    bonus += 10


                if change <= -15:

                    bonus += 10


                if "Short Crowd Overloaded" in text:

                    bonus += 10


                if "OI Falling After Dump" in text:

                    bonus += 10


                if "Dump Capitulation" in text:

                    bonus += 15




            # =================================================
            # FINAL AI SCORE
            # =================================================


            score = (

                probability * 0.65

                +

                confirm_score * 0.20

                +

                bonus * 0.15

            )


            score = int(score)



            if score > 100:

                score = 100




            final["ai_score"] = score




            # =================================================
            # QUALITY
            # =================================================


            if score >= 75:


                status = "🔥 SNIPER SETUP"



            elif score >= 65:


                status = "⚡ HIGH QUALITY"



            elif score >= 55:


                status = "👀 WATCHLIST"



            else:


                status = "EARLY SETUP"





            final["ai_status"] = status


            item["final"] = final




            # حذف فقط موارد ضعیف

            if score >= 55:


                filtered.append(item)



        except Exception as e:


            print(
                "FILTER ERROR:",
                e
            )




    # مرتب سازی از قوی ترین

    filtered.sort(

        key=lambda x:

        x.get(
            "final",
            {}
        )
        .get(
            "ai_score",
            0
        ),

        reverse=True

    )



    return filtered