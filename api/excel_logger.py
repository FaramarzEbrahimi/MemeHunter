# ============================================================
# MEMEHUNTER V8.9
# EXCEL SIGNAL LOGGER
#
# AI + SMART MONEY READY VERSION
#
# SAFE MIGRATION
#
# ============================================================


from openpyxl import Workbook, load_workbook
from datetime import datetime
import os



# ============================================================
# FILE
# ============================================================


EXCEL_FILE = "data/signals.xlsx"





# ============================================================
# HEADERS V8.9 + AI
# ============================================================


HEADERS = [

    "TIME",

    "SYMBOL",

    "DIRECTION",

    "LEVEL",


    "SCORE",

    "CONFIDENCE",


    "MARKET SCORE",

    "DERIVATIVES SCORE",

    "EXHAUSTION SCORE",


    "ENTRY",

    "STOP LOSS",

    "TP1",

    "TP2",


    "REASON",


    # ======================
    # SMART MONEY
    # ======================

    "SMART MONEY DIRECTION",

    "SMART MONEY SCORE",

    "SMART MONEY CONFIDENCE",

    "SMART MONEY REASON",



    # ======================
    # AI REVIEW
    # ======================

    "AI APPROVED",

    "AI CONFIDENCE",

    "AI SUMMARY",

    "AI REASON",

    "AI MODEL",

    "AI RISK",

    "AI LATENCY"


]





# ============================================================
# CREATE / MIGRATE EXCEL
# ============================================================


def create_excel():


    folder = os.path.dirname(
        EXCEL_FILE
    )


    if folder and not os.path.exists(folder):

        os.makedirs(folder)



    # ---------------------------------
    # Create new file
    # ---------------------------------

    if not os.path.exists(EXCEL_FILE):


        wb = Workbook()


        ws = wb.active


        ws.title = "Signals"


        ws.append(
            HEADERS
        )


        wb.save(
            EXCEL_FILE
        )


        return





    # ---------------------------------
    # Existing file migration
    # ---------------------------------


    wb = load_workbook(
        EXCEL_FILE
    )


    ws = wb["Signals"]



    existing_headers = [

        cell.value

        for cell in ws[1]

    ]



    changed = False



    for header in HEADERS:


        if header not in existing_headers:


            ws.cell(

                row=1,

                column=ws.max_column + 1

            ).value = header


            changed = True



    if changed:


        wb.save(
            EXCEL_FILE
        )





# ============================================================
# SAFE FUNCTIONS
# ============================================================


def safe_number(

        value,

        default=0

):


    try:


        if value is None:

            return default


        return float(value)



    except:


        return default





def safe_dict(value):


    if isinstance(value, dict):

        return value


    return {}





def safe_text(value):


    if value is None:

        return ""


    return str(value)





# ============================================================
# SAVE SIGNAL
# ============================================================


def save_signal(signal):


    try:


        create_excel()



        wb = load_workbook(
            EXCEL_FILE
        )


        ws = wb["Signals"]





        hunter = safe_dict(

            signal.get(
                "hunter_score"
            )

        )



        decision = safe_dict(

            signal.get(
                "decision"
            )

        )



        smart_vote = safe_dict(

            decision.get(
                "smart_money"
            )

        )



        ai_review = safe_dict(

            signal.get(
                "ai_review"
            )

        )





        # ==========================
        # ENTRY
        # ==========================


        entry_zone = signal.get(

            "entry_zone",

            None

        )


        if isinstance(entry_zone, dict):


            entry = (

                str(
                    entry_zone.get(
                        "low",
                        ""
                    )
                )

                +

                " - "

                +

                str(
                    entry_zone.get(
                        "high",
                        ""
                    )
                )

            )


        else:


            entry = safe_text(
                entry_zone
            )





        # ==========================
        # REASONS
        # ==========================


        reasons = signal.get(

            "reasons",

            []

        )


        if not isinstance(
            reasons,
            list
        ):


            reasons = [

                safe_text(
                    reasons
                )

            ]





        smart_reasons = smart_vote.get(

            "reasons",

            []

        )


        if isinstance(
            smart_reasons,
            list
        ):


            smart_reason_text = ", ".join(

                smart_reasons

            )


        else:


            smart_reason_text = safe_text(
                smart_reasons
            )





        ai_reasons = ai_review.get(

            "cons",

            []

        )


        if isinstance(
            ai_reasons,
            list
        ):


            ai_reason_text = ", ".join(
                ai_reasons
            )


        else:


            ai_reason_text = safe_text(
                ai_reasons
            )






        # ==========================
        # APPEND ROW
        # ==========================


        row = [

            signal.get(
                "time",
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ),


            signal.get(
                "symbol",
                ""
            ),


            signal.get(
                "direction",
                decision.get(
                    "direction",
                    ""
                )
            ),


            signal.get(
                "level",
                decision.get(
                    "signal_level",
                    ""
                )
            ),


            safe_number(
                signal.get(
                    "score",
                    hunter.get(
                        "total_score",
                        0
                    )
                )
            ),


            safe_number(
                signal.get(
                    "confidence",
                    decision.get(
                        "confidence",
                        0
                    )
                )
            ),


            safe_number(
                signal.get(
                    "market_score",
                    0
                )
            ),


            safe_number(
                signal.get(
                    "derivatives_score",
                    0
                )
            ),


            safe_number(
                signal.get(
                    "exhaustion_score",
                    0
                )
            ),



            entry,


            signal.get(
                "stop_loss",
                ""
            ),


            signal.get(
                "tp1",
                ""
            ),


            signal.get(
                "tp2",
                ""
            ),



            ", ".join(
                reasons
            ),



            # SMART MONEY

            smart_vote.get(
                "direction",
                ""
            ),


            smart_vote.get(
                "raw",
                {}
            ).get(
                "smart_money_score",
                0
            ),


            smart_vote.get(
                "confidence",
                0
            ),


            smart_reason_text,



            # AI


            ai_review.get(
                "approved",
                ""
            ),


            ai_review.get(
                "confidence",
                0
            ),


            ai_review.get(
                "summary",
                ""
            ),


            ai_reason_text,


            ai_review.get(
                "model",
                ai_review.get(
                    "provider",
                    ""
                )
            ),


            ai_review.get(
                "risk",
                ""
            ),


            ai_review.get(
                "latency_ms",
                0
            )

        ]



        ws.append(row)



        wb.save(
            EXCEL_FILE
        )


        return True




    except Exception as e:


        print(
            "EXCEL LOGGER ERROR:",
            e
        )


        return False





# ============================================================
# COMPATIBILITY
# ============================================================


def log_signal(signal):

    return save_signal(signal)