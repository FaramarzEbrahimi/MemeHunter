"""
============================================================
MEMEHUNTER V9 OLLAMA PROVIDER
------------------------------------------------------------
Communication layer between MemeHunter AI and Ollama
============================================================
"""


import time
import requests_compat as requests


from ..ai_config import (
    OLLAMA_HOST,
    AI_MODEL,
    AI_TIMEOUT,
    AI_MAX_RETRIES
)


class OllamaProvider:
    """
    Ollama Local Model Provider
    """


    def __init__(self):

        self.host = OLLAMA_HOST
        self.model = AI_MODEL
        self.timeout = AI_TIMEOUT
        self.max_retries = AI_MAX_RETRIES


    def generate(self, prompt: str, system_prompt: str = "") -> dict:
        """
        Send prompt to Ollama and return response.
        """

        url = f"{self.host}/api/generate"


        payload = {

            "model": self.model,

            "prompt": prompt,

            "system": system_prompt,

            "stream": False,

            "format": "json",

        }


        last_error = None


        for attempt in range(self.max_retries + 1):

            try:

                start = time.time()


                response = requests.post(
                    url,
                    json=payload,
                    timeout=self.timeout
                )


                response.raise_for_status()


                data = response.json()


                latency = int(
                    (time.time() - start) * 1000
                )


                return {

                    "success": True,

                    "response": data.get(
                        "response",
                        ""
                    ),

                    "latency_ms": latency,

                    "model": self.model,

                    "error": None

                }


            except Exception as e:

                last_error = str(e)

                time.sleep(1)



        return {

            "success": False,

            "response": "",

            "latency_ms": 0,

            "model": self.model,

            "error": last_error

        }