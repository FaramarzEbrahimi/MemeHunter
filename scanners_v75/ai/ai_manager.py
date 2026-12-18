"""
============================================================
MEMEHUNTER V9 AI MANAGER
------------------------------------------------------------
Main controller for AI Reviewer pipeline
============================================================
"""


from .ai_config import (
    AI_ENABLED,
    AI_PROVIDER
)


from .ai_prompt import (
    SYSTEM_PROMPT,
    build_prompt
)


from .ai_parser import (
    parse_ai_response
)


from .ai_models import (
    AIReview
)


from .ai_logger import (
    log_ai_request,
    log_ai_response,
    log_ai_error
)


from .providers.ollama_provider import (
    OllamaProvider
)



class AIManager:
    """
    Main AI Controller
    """


    def __init__(self):

        self.provider = None


        if AI_PROVIDER == "ollama":

            self.provider = OllamaProvider()



    def review_signal(
        self,
        signal_data: dict
    ) -> AIReview:
        """
        Review a MemeHunter signal.
        """


        # ---------------------------------
        # AI Disabled
        # ---------------------------------

        if not AI_ENABLED:

            return AIReview.failed(
                "AI Disabled"
            )


        try:

            # Build prompt

            prompt = build_prompt(
                signal_data
            )


            # Log request

            log_ai_request(
                prompt,
                self.provider.model if self.provider else "none"
            )


            # Call provider

            if self.provider is None:

                return AIReview.failed(
                    "No AI provider available"
                )


            result = self.provider.generate(
                prompt,
                SYSTEM_PROMPT
            )


            # Provider failed

            if not result.get(
                "success",
                False
            ):

                log_ai_error(
                    result.get(
                        "error",
                        "Unknown error"
                    )
                )


                return AIReview.failed(
                    result.get(
                        "error",
                        "AI Error"
                    )
                )



            # Parse response

            review = parse_ai_response(
                result.get(
                    "response",
                    ""
                )
            )


            # ====================================================
            # FIX: Handle both object and dict
            # ====================================================

            if isinstance(review, AIReview):

                # Already an AIReview object
                review.provider = AI_PROVIDER
                review.model = result.get("model", "")
                review.latency_ms = result.get("latency_ms", 0)

            elif isinstance(review, dict):

                # Convert dict to AIReview
                ai_review = AIReview(
                    approved=review.get("approved", False),
                    confidence=review.get("confidence", 0),
                    risk=review.get("risk", "UNKNOWN"),
                    summary=review.get("summary", ""),
                    pros=review.get("pros", []),
                    cons=review.get("cons", []),
                    warnings=review.get("warnings", [])
                )

                ai_review.provider = AI_PROVIDER
                ai_review.model = result.get("model", "")
                ai_review.latency_ms = result.get("latency_ms", 0)
                ai_review.success = review.get("success", True)
                ai_review.error = review.get("error", None)
                ai_review.raw_response = review.get("raw_response", "")

                review = ai_review

            else:

                # Unknown type, create failed review
                return AIReview.failed(
                    "Invalid review response type"
                )


            # Log response

            log_ai_response(
                review.to_dict() if hasattr(review, "to_dict") else review
            )


            return review



        except Exception as e:


            log_ai_error(
                str(e)
            )


            return AIReview.failed(
                str(e)
            )


# ============================================================
# END
# ============================================================