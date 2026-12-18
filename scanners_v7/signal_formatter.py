# ============================================================
# MEMEHUNTER V7
# SIGNAL FORMATTER
# ============================================================


def format_signal_message(data):


    message = f"""
🔥 <b>MEMEHUNTER V7 SIGNAL</b>

<b>Symbol:</b> {data['symbol']}

<b>SIDE:</b> {data['signal']}

<b>Probability:</b> {data['probability']}%

<b>Status:</b> {data['level']}


<b>Entry:</b>
{data['entry']}


<b>Stop Loss:</b>
{data['stop_loss']}


<b>TP1:</b>
{data['tp1']}


<b>TP2:</b>
{data['tp2']}


<b>Reasons:</b>
"""


    for reason in data["reasons"]:


        message += f"\n✔ {reason}"



    return message