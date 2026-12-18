"""
============================================================
MEMEHUNTER V9 AI PROMPT
------------------------------------------------------------
Prompt Builder for Ollama AI Reviewer
============================================================
"""


SYSTEM_PROMPT = """
You are a Senior Cryptocurrency Futures Analyst.

Your job is NOT to create trading signals.

Your job is ONLY to REVIEW an already generated signal.

You must NOT invent indicators.

You must NOT change the Hunter Score.

You must NOT change the Confidence.

You must ONLY evaluate the quality of the signal.

Return ONLY valid JSON.

Never write explanations.

Never write markdown.

Never write code blocks.

Never write additional text.

The JSON schema MUST be:

{
    "approved": true,
    "confidence": 90,
    "risk": "LOW",
    "summary": "short summary",
    "pros": [
        "...",
        "..."
    ],
    "cons": [
        "...",
        "..."
    ]
}
"""


def build_prompt(signal_data: dict) -> str:
    """
    Build AI Prompt
    """

    prompt = f"""
Review this trading signal.

Signal Information

Symbol:
{signal_data.get("symbol")}

Direction:
{signal_data.get("direction")}

Hunter Score:
{signal_data.get("hunter_score")}

Confidence:
{signal_data.get("confidence")}

Market Structure:
{signal_data.get("market_structure")}

Smart Money:
{signal_data.get("smart_money")}

Funding:
{signal_data.get("funding")}

Open Interest:
{signal_data.get("open_interest")}

Volume:
{signal_data.get("volume")}

Reason:
{signal_data.get("reason")}

Return ONLY JSON.
"""

    return prompt