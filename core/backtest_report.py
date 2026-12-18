# ============================================================
# MEMEHUNTER V8.9
# BACKTEST REPORT ENGINE V7 FINAL
#
# AI LOGGER + SMART MONEY REPORT
#
# ONLY REPORT LAYER
#
# NO STRATEGY CHANGE
# NO SCORE CHANGE
# NO DECISION CHANGE
# ============================================================


import os
import sys

from openpyxl import (
    Workbook,
    load_workbook
)

from statistics import mean


# ============================================================
# PROJECT ROOT
# ============================================================

def get_project_root():

    if getattr(sys, "frozen", False):

        return os.path.dirname(
            sys.executable
        )


    return os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )



BASE_DIR = get_project_root()

os.chdir(BASE_DIR)



# ============================================================
# PATHS
# ============================================================

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)


INPUT_FILE = os.path.join(
    DATA_DIR,
    "backtest_results.xlsx"
)


OUTPUT_FILE = os.path.join(
    DATA_DIR,
    "performance_report.xlsx"
)



# ============================================================
# HELPERS
# ============================================================

def safe_float(value):

    try:

        return float(value)

    except:

        return 0.0



def safe_mean(values):

    if not values:

        return 0


    return round(
        mean(values),
        2
    )



def percentage(value,total):

    if total == 0:

        return 0


    return round(
        (value / total) * 100,
        2
    )



# ============================================================
# LOAD BACKTEST
# ============================================================

def load_results():

    if not os.path.exists(INPUT_FILE):

        print(
            "BACKTEST FILE NOT FOUND:",
            INPUT_FILE
        )

        return []



    wb = load_workbook(
        INPUT_FILE
    )


    ws = wb.active


    headers = [

        c.value

        for c in ws[1]

    ]


    results = []



    for row in ws.iter_rows(
        min_row=2,
        values_only=True
    ):


        results.append(

            dict(

                zip(

                    headers,

                    row

                )

            )

        )


    return results



# ============================================================
# MAIN ANALYSIS
# ============================================================

def build_report():


    trades = load_results()



    if not trades:


        print(
            "NO BACKTEST DATA"
        )

        return False



    total = len(trades)


    closed = 0

    wins = 0

    losses = 0


    total_pnl = 0


    pnl_values = []


    ai_conf = []

    ai_latency = []


    sm_scores = []

    sm_conf = []



    ai_true = 0

    ai_false = 0



    sm_long = 0

    sm_short = 0



    levels = {}

    directions = {}

    ai_models = {}



    conflict = []



    for trade in trades:



        result = str(

            trade.get(

                "RESULT",

                ""

            )

        )



        pnl = safe_float(

            trade.get(

                "PNL %"

            )

        )



        total_pnl += pnl


        pnl_values.append(
            pnl
        )



        if result != "NO HIT":

            closed += 1



        if result in (

            "TP1 HIT",

            "TP2 HIT"

        ):

            wins += 1



        elif result == "STOP LOSS":

            losses += 1



        # ==========================
        # AI
        # ==========================


        ai = str(

            trade.get(

                "AI APPROVED",

                ""

            )

        )


        if ai.upper() == "TRUE":

            ai_true += 1


        elif ai:

            ai_false += 1



        ai_conf.append(

            safe_float(

                trade.get(

                    "AI CONFIDENCE"

                )

            )

        )


        ai_latency.append(

            safe_float(

                trade.get(

                    "AI LATENCY"

                )

            )

        )



        model = trade.get(

            "AI MODEL",

            "UNKNOWN"

        )


        ai_models[model] = (

            ai_models.get(

                model,

                0

            )

            + 1

        )



        # ==========================
        # SMART MONEY
        # ==========================


        sm_direction = trade.get(

            "SMART MONEY DIRECTION",

            ""

        )


        if sm_direction == "LONG":

            sm_long += 1


        elif sm_direction == "SHORT":

            sm_short += 1



        sm_scores.append(

            safe_float(

                trade.get(

                    "SMART MONEY SCORE"

                )

            )

        )



        sm_conf.append(

            safe_float(

                trade.get(

                    "SMART MONEY CONFIDENCE"

                )

            )

        )



        # ==========================
        # CONFLICT
        # ==========================


        direction = trade.get(

            "DIRECTION"

        )


        if (

            direction

            and

            sm_direction

            and

            direction != sm_direction

        ):


            conflict.append(

                [

                    trade.get("SYMBOL"),

                    direction,

                    sm_direction,

                    result,

                    pnl

                ]

            )



        # ==========================
        # LEVEL
        # ==========================


        level = trade.get(

            "LEVEL",

            "UNKNOWN"

        )


        if level not in levels:


            levels[level] = []


        levels[level].append(

            pnl

        )



        # ==========================
        # DIRECTION
        # ==========================


        if direction not in directions:


            directions[direction] = []



        directions[direction].append(

            pnl

        )



    # ادامه در قسمت 2/3    # ============================================================
    # CREATE EXCEL
    # ============================================================


    if not os.path.exists(DATA_DIR):

        os.makedirs(
            DATA_DIR
        )



    wb = Workbook()



    # ============================================================
    # SUMMARY
    # ============================================================


    ws = wb.active

    ws.title = "Summary"



    ws.append(

        [

            "METRIC",

            "VALUE"

        ]

    )



    summary_rows = [

        (

            "TOTAL SIGNALS",

            total

        ),

        (

            "CLOSED TRADES",

            closed

        ),

        (

            "WIN RATE %",

            percentage(

                wins,

                closed

            )

        ),

        (

            "WINS",

            wins

        ),

        (

            "LOSSES",

            losses

        ),

        (

            "TOTAL PNL %",

            round(

                total_pnl,

                2

            )

        ),

        (

            "AVERAGE PNL %",

            round(

                total_pnl / total,

                2

            )

            if total

            else 0

        ),

        (

            "AI APPROVED",

            ai_true

        ),

        (

            "AI REJECTED",

            ai_false

        ),

        (

            "AI AVG CONFIDENCE",

            safe_mean(

                ai_conf

            )

        ),

        (

            "AI AVG LATENCY",

            safe_mean(

                ai_latency

            )

        ),

        (

            "SMART MONEY AVG SCORE",

            safe_mean(

                sm_scores

            )

        ),

        (

            "SMART MONEY AVG CONF",

            safe_mean(

                sm_conf

            )

        ),

        (

            "SMART MONEY LONG",

            sm_long

        ),

        (

            "SMART MONEY SHORT",

            sm_short

        )

    ]



    for row in summary_rows:

        ws.append(row)





    # ============================================================
    # LEVEL ANALYSIS
    # ============================================================


    ws2 = wb.create_sheet(

        "Levels"

    )


    ws2.append(

        [

            "LEVEL",

            "TRADES",

            "TOTAL PNL",

            "AVG PNL"

        ]

    )



    for level, values in levels.items():


        ws2.append(

            [

                level,

                len(values),

                round(

                    sum(values),

                    2

                ),

                safe_mean(

                    values

                )

            ]

        )





    # ============================================================
    # DIRECTION ANALYSIS
    # ============================================================


    ws3 = wb.create_sheet(

        "Directions"

    )



    ws3.append(

        [

            "DIRECTION",

            "TRADES",

            "TOTAL PNL",

            "AVG PNL"

        ]

    )



    for direction, values in directions.items():


        ws3.append(

            [

                direction,

                len(values),

                round(

                    sum(values),

                    2

                ),

                safe_mean(

                    values

                )

            ]

        )





    # ============================================================
    # AI ANALYSIS
    # ============================================================


    ws4 = wb.create_sheet(

        "AI Analysis"

    )



    ws4.append(

        [

            "AI MODEL",

            "CALLS"

        ]

    )



    for model,count in ai_models.items():


        ws4.append(

            [

                model,

                count

            ]

        )





    # ============================================================
    # SMART MONEY ANALYSIS
    # ============================================================


    ws5 = wb.create_sheet(

        "Smart Money Analysis"

    )



    ws5.append(

        [

            "METRIC",

            "VALUE"

        ]

    )



    sm_rows = [

        (

            "LONG SIGNALS",

            sm_long

        ),

        (

            "SHORT SIGNALS",

            sm_short

        ),

        (

            "AVERAGE SCORE",

            safe_mean(

                sm_scores

            )

        ),

        (

            "AVERAGE CONFIDENCE",

            safe_mean(

                sm_conf

            )

        )

    ]



    for row in sm_rows:


        ws5.append(row)





    # ============================================================
    # AI - SMART MONEY CONFLICT
    # ============================================================


    ws6 = wb.create_sheet(

        "AI-SM Conflict"

    )



    ws6.append(

        [

            "SYMBOL",

            "HUNTER",

            "SMART MONEY",

            "RESULT",

            "PNL %"

        ]

    )



    for item in conflict:


        ws6.append(item)





    # ============================================================
    # EXIT ANALYSIS
    # ============================================================


    ws7 = wb.create_sheet(

        "Exit Analysis"

    )



    ws7.append(

        [

            "RESULT",

            "COUNT",

            "TOTAL PNL"

        ]

    )



    exits = {}



    for trade in trades:


        result = trade.get(

            "RESULT",

            "UNKNOWN"

        )


        pnl = safe_float(

            trade.get(

                "PNL %"

            )

        )


        if result not in exits:


            exits[result] = []



        exits[result].append(

            pnl

        )



    for name, values in exits.items():


        ws7.append(

            [

                name,

                len(values),

                round(

                    sum(values),

                    2

                )

            ]

        )





    # ادامه در قسمت 3/3    # ============================================================
    # AUTO COLUMN WIDTH
    # ============================================================


    for sheet in wb:


        for column_cells in sheet.columns:


            max_length = 0


            column_letter = (

                column_cells[0]

                .column_letter

            )


            for cell in column_cells:


                if cell.value is not None:


                    max_length = max(

                        max_length,

                        len(

                            str(

                                cell.value

                            )

                        )

                    )



            sheet.column_dimensions[

                column_letter

            ].width = max_length + 3



            # Freeze Header

            sheet.freeze_panes = "A2"





    # ============================================================
    # SAVE REPORT
    # ============================================================


    wb.save(

        OUTPUT_FILE

    )



    print()

    print("=" * 60)

    print(

        "MEMEHUNTER V8.9 PERFORMANCE REPORT V7 CREATED"

    )

    print(

        OUTPUT_FILE

    )

    print("=" * 60)



    return True





# ============================================================
# DIRECT RUN
# ============================================================


if __name__ == "__main__":


    print("=" * 60)

    print(

        "MEMEHUNTER V8.9 BACKTEST REPORT ENGINE V7 FINAL"

    )

    print("=" * 60)



    build_report()