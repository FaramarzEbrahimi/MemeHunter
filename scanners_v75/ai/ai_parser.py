# ============================================================
# MEMEHUNTER V9
# AI PARSER V1.1
#
# FIXED: Better JSON error handling
# ============================================================

import json
import re


def parse_ai_response(raw_response: str) -> dict:
    """
    Parse AI response with robust error handling.

    Returns:
        {
            "approved": bool,
            "confidence": int,
            "risk": str,
            "summary": str,
            "pros": list,
            "cons": list,
            "warnings": list,
            "success": bool,
            "error": str or None
        }
    """

    default_result = {
        "approved": False,
        "confidence": 0,
        "risk": "UNKNOWN",
        "summary": "",
        "pros": [],
        "cons": [],
        "warnings": [],
        "success": False,
        "error": None,
        "raw_response": raw_response
    }

    if not raw_response:
        default_result["error"] = "Empty response"
        return default_result

    try:
        # ====================================================
        # Step 1: Try direct JSON parse
        # ====================================================

        try:
            data = json.loads(raw_response.strip())
            return _parse_valid_json(data, raw_response)
        except json.JSONDecodeError:
            pass

        # ====================================================
        # Step 2: Try to extract JSON from text
        # ====================================================

        # Find JSON-like content between { and }
        json_match = re.search(
            r'\{[^{}]*\}',
            raw_response,
            re.DOTALL
        )

        if json_match:
            try:
                data = json.loads(json_match.group())
                return _parse_valid_json(data, raw_response)
            except json.JSONDecodeError:
                pass

        # Find JSON with nested braces
        json_match = re.search(
            r'\{[^{}]*\{[^{}]*\}[^{}]*\}',
            raw_response,
            re.DOTALL
        )

        if json_match:
            try:
                data = json.loads(json_match.group())
                return _parse_valid_json(data, raw_response)
            except json.JSONDecodeError:
                pass

        # ====================================================
        # Step 3: Try to fix common JSON issues
        # ====================================================

        fixed = raw_response

        # Remove markdown code blocks
        fixed = re.sub(r'```json\s*', '', fixed)
        fixed = re.sub(r'```\s*', '', fixed)

        # Fix trailing commas
        fixed = re.sub(r',\s*}', '}', fixed)
        fixed = re.sub(r',\s*]', ']', fixed)

        # Fix missing quotes around keys
        fixed = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', fixed)

        # Fix single quotes to double quotes
        fixed = fixed.replace("'", '"')

        # Fix boolean values
        fixed = re.sub(r':\s*True\s*([,}])', r': true\1', fixed)
        fixed = re.sub(r':\s*False\s*([,}])', r': false\1', fixed)
        fixed = re.sub(r':\s*None\s*([,}])', r': null\1', fixed)

        try:
            data = json.loads(fixed)
            return _parse_valid_json(data, raw_response)
        except json.JSONDecodeError:
            pass

        # ====================================================
        # Step 4: Manual extraction as last resort
        # ====================================================

        result = default_result.copy()
        result["success"] = True
        result["error"] = "Parsed with manual extraction"

        # Extract approved
        approved_match = re.search(
            r'"approved"\s*:\s*(true|false)',
            raw_response,
            re.IGNORECASE
        )
        if approved_match:
            result["approved"] = approved_match.group(1).lower() == "true"

        # Extract confidence
        confidence_match = re.search(
            r'"confidence"\s*:\s*(\d+)',
            raw_response
        )
        if confidence_match:
            result["confidence"] = min(100, int(confidence_match.group(1)))

        # Extract risk
        risk_match = re.search(
            r'"risk"\s*:\s*"([^"]+)"',
            raw_response
        )
        if risk_match:
            result["risk"] = risk_match.group(1).upper()

        # Extract summary
        summary_match = re.search(
            r'"summary"\s*:\s*"([^"]+)"',
            raw_response
        )
        if summary_match:
            result["summary"] = summary_match.group(1)

        return result

    except Exception as e:
        default_result["error"] = str(e)
        return default_result


def _parse_valid_json(data: dict, raw_response: str) -> dict:
    """
    Parse valid JSON data into standard format.
    """
    result = {
        "approved": data.get("approved", False),
        "confidence": data.get("confidence", 0),
        "risk": data.get("risk", "UNKNOWN"),
        "summary": data.get("summary", ""),
        "pros": data.get("pros", []),
        "cons": data.get("cons", []),
        "warnings": data.get("warnings", []),
        "success": True,
        "error": None,
        "raw_response": raw_response
    }

    # Ensure confidence is within bounds
    try:
        result["confidence"] = min(100, max(0, int(result["confidence"])))
    except:
        result["confidence"] = 0

    # Ensure risk is uppercase
    result["risk"] = result["risk"].upper()

    return result


# ============================================================
# END
# ============================================================