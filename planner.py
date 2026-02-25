import json


def parse_plan(raw_output: str):
    """
    Parses LLM output into structured plan.
    Enforces minimal schema validation.
    """

    try:
        plan = json.loads(raw_output)
    except Exception:
        return {
            "valid": False,
            "error": "Invalid JSON format",
            "raw_output": raw_output
        }

    # --- Schema Validation ---
    if not isinstance(plan, dict):
        return {
            "valid": False,
            "error": "Plan is not a JSON object",
            "raw_output": raw_output
        }

    if "action" not in plan:
        return {
            "valid": False,
            "error": "Missing 'action' field",
            "raw_output": raw_output
        }

    # Amount is optional for some actions, but validate if present
    if "amount" in plan and not isinstance(plan["amount"], (int, float)):
        return {
            "valid": False,
            "error": "'amount' must be numeric",
            "raw_output": raw_output
        }

    return {
        "valid": True,
        "plan": plan
    }