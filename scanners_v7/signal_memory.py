# ============================================================
# MEMEHUNTER V7
# SIGNAL MEMORY
#
# Prevent duplicate Telegram alerts
# ============================================================


import time



# ذخیره سیگنال‌های ارسال شده

_sent_signals = {}



# مدت زمان جلوگیری از تکرار
# 30 دقیقه

MEMORY_TIME = 30 * 60





def is_new_signal(symbol, side, probability):


    key = f"{symbol}_{side}"



    current_time = time.time()



    # اگر قبلاً ارسال شده

    if key in _sent_signals:


        old_probability, old_time = _sent_signals[key]



        # هنوز داخل زمان حافظه هست

        if current_time - old_time < MEMORY_TIME:



            # فقط اگر امتیاز خیلی بهتر شد اجازه ارسال بده

            if probability <= old_probability + 10:


                return False





    # ذخیره سیگنال جدید

    _sent_signals[key] = (

        probability,

        current_time

    )



    return True





def clear_memory():


    global _sent_signals


    _sent_signals = {}