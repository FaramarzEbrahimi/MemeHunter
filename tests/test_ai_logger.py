import sys
import os


ROOT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(
    0,
    ROOT_DIR
)


from scanners_v75.ai.ai_logger import (
    log_ai_request,
    log_ai_response,
    log_ai_error
)


log_ai_request(
    "TEST PROMPT",
    "qwen3:8b"
)


log_ai_response(
    {
        "success": True,
        "test": True
    }
)


log_ai_error(
    "TEST ERROR"
)


print("AI LOGGER TEST OK")