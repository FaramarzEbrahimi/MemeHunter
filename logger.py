# ============================================================
# MEMEHUNTER V7.5
# LOGGER SYSTEM
#
# Features:
# - Console Logging
# - File Logging
# - Timestamp
# - 24/7 Scanner Ready
# ============================================================


import logging
import os
from datetime import datetime



# ============================================================
# LOG DIRECTORY
# ============================================================


LOG_DIR = "logs"


if not os.path.exists(LOG_DIR):

    os.makedirs(LOG_DIR)



# ============================================================
# DAILY LOG FILE
# ============================================================


log_file = os.path.join(

    LOG_DIR,

    f"memehunter_{datetime.now().strftime('%Y-%m-%d')}.log"

)



# ============================================================
# LOGGER CONFIG
# ============================================================


logger = logging.getLogger(

    "MEMEHUNTER"

)


logger.setLevel(

    logging.INFO

)



# Prevent duplicate handlers

if not logger.handlers:



    # ----------------------------
    # FILE HANDLER
    # ----------------------------


    file_handler = logging.FileHandler(

        log_file,

        encoding="utf-8"

    )


    file_handler.setLevel(

        logging.INFO

    )




    # ----------------------------
    # CONSOLE HANDLER
    # ----------------------------


    console_handler = logging.StreamHandler()


    console_handler.setLevel(

        logging.INFO

    )




    # ----------------------------
    # FORMAT
    # ----------------------------


    formatter = logging.Formatter(

        "%(asctime)s | %(levelname)s | %(message)s",

        datefmt="%Y-%m-%d %H:%M:%S"

    )



    file_handler.setFormatter(

        formatter

    )


    console_handler.setFormatter(

        formatter

    )



    logger.addHandler(

        file_handler

    )


    logger.addHandler(

        console_handler

    )





# ============================================================
# HELPER FUNCTIONS
# ============================================================


def log_info(message):


    logger.info(

        message

    )




def log_warning(message):


    logger.warning(

        message

    )




def log_error(message):


    logger.error(

        message

    )




def log_debug(message):


    logger.debug(

        message

    )




# ============================================================
# TEST
# ============================================================


if __name__ == "__main__":


    log_info(

        "MEMEHUNTER LOGGER STARTED"

    )