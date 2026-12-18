"""
============================================================
MEMEHUNTER V9 AI LOGGER
------------------------------------------------------------
Logging system for AI Reviewer
============================================================
"""


import os
import json
import logging
from datetime import datetime


from .ai_config import (
    AI_LOG_FOLDER,
    AI_LOG_FILE,
    AI_ENABLE_LOG
)


# ---------------------------------------------------------
# Create log directory
# ---------------------------------------------------------

os.makedirs(
    AI_LOG_FOLDER,
    exist_ok=True
)


# ---------------------------------------------------------
# Logger Setup
# ---------------------------------------------------------

logger = logging.getLogger(
    "MemeHunter_AI"
)


if not logger.handlers:

    logger.setLevel(logging.INFO)


    file_handler = logging.FileHandler(
        os.path.join(
            AI_LOG_FOLDER,
            AI_LOG_FILE
        ),
        encoding="utf-8"
    )


    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )


    file_handler.setFormatter(
        formatter
    )


    logger.addHandler(
        file_handler
    )


# ---------------------------------------------------------
# Public Functions
# ---------------------------------------------------------


def log_ai_event(
    event: str,
    data: dict
):
    """
    General AI event logger.
    """


    if not AI_ENABLE_LOG:
        return


    try:

        payload = {

            "event": event,

            "time": datetime.utcnow().isoformat(),

            "data": data

        }


        logger.info(
            json.dumps(
                payload,
                ensure_ascii=False
            )
        )


    except Exception as e:

        logger.error(
            f"LOGGER ERROR: {e}"
        )



def log_ai_request(
    prompt: str,
    model: str
):
    """
    Log AI request.
    """


    log_ai_event(
        "AI_REQUEST",
        {
            "model": model,
            "prompt": prompt
        }
    )



def log_ai_response(
    response: dict
):
    """
    Log AI response.
    """


    log_ai_event(
        "AI_RESPONSE",
        response
    )



def log_ai_error(
    error: str
):
    """
    Log AI error.
    """


    log_ai_event(
        "AI_ERROR",
        {
            "error": error
        }
    )