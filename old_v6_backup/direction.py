# ============================================================
# MEMEHUNTER AI V2
# DIRECTION ENGINE V1
# PUMP / DUMP LOGIC
# ============================================================



def detect_direction(candidate):


    result = {


        "side": "NEUTRAL",


        "type": candidate.get(
            "type",
            ""
        ),


        "bonus": 0,


        "reason": []

    }



    change = candidate.get(
        "change",
        0
    )



    # ========================================================
    # PUMP -> SHORT HUNT
    # ========================================================


    if candidate.get("type") == "PUMP":


        result["side"] = "SHORT"



        result["bonus"] += 15



        result["reason"].append(

            "Strong Pump Reversal Candidate"

        )



        if change > 50:


            result["bonus"] += 10


            result["reason"].append(

                "Extreme Pump Extension"

            )



    # ========================================================
    # DUMP -> LONG HUNT
    # ========================================================


    elif candidate.get("type") == "DUMP":


        result["side"] = "LONG"



        result["bonus"] += 15



        result["reason"].append(

            "Strong Dump Recovery Candidate"

        )



        if change < -30:


            result["bonus"] += 10


            result["reason"].append(

                "Extreme Dump Extension"

            )




    return result