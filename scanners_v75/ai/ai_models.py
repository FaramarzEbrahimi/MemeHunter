"""
============================================================
MEMEHUNTER V9 AI MODELS
------------------------------------------------------------
Standard data models for AI Reviewer
============================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class AIReview:
    """
    Standard AI Review object.

    Every AI Provider must return this object.
    """

    # -----------------------------------------
    # Main Decision
    # -----------------------------------------

    approved: bool = False

    confidence: int = 0

    risk: str = "UNKNOWN"

    summary: str = ""

    # -----------------------------------------
    # Analysis
    # -----------------------------------------

    pros: List[str] = field(default_factory=list)

    cons: List[str] = field(default_factory=list)

    warnings: List[str] = field(default_factory=list)

    # -----------------------------------------
    # Metadata
    # -----------------------------------------

    provider: str = ""

    model: str = ""

    latency_ms: int = 0

    tokens: int = 0

    prompt_version: str = "1.0"

    timestamp: str = field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )

    # -----------------------------------------
    # Status
    # -----------------------------------------

    success: bool = True

    error: Optional[str] = None

    raw_response: Optional[str] = None

    # -----------------------------------------
    # Helper Methods
    # -----------------------------------------

    def is_high_confidence(self) -> bool:
        return self.confidence >= 80

    def is_low_risk(self) -> bool:
        return self.risk.upper() == "LOW"

    def to_dict(self):
        return {
            "approved": self.approved,
            "confidence": self.confidence,
            "risk": self.risk,
            "summary": self.summary,
            "pros": self.pros,
            "cons": self.cons,
            "warnings": self.warnings,
            "provider": self.provider,
            "model": self.model,
            "latency_ms": self.latency_ms,
            "tokens": self.tokens,
            "prompt_version": self.prompt_version,
            "timestamp": self.timestamp,
            "success": self.success,
            "error": self.error,
            "raw_response": self.raw_response,
        }

    @classmethod
    def failed(cls, message: str):
        """
        Return failed review object.
        """

        return cls(
            success=False,
            approved=False,
            confidence=0,
            risk="UNKNOWN",
            error=message,
        )