import json

# Load contract once
with open("contract.json") as f:
    CONTRACTS = json.load(f)


def detect_drift(identity: str, plan: dict):
    """
    Pure drift detection.
    Implements D(P, C) = 1 if violation else 0.
    Does NOT enforce. Only evaluates.
    """

    contract = CONTRACTS.get(identity)

    if not contract:
        return {
            "drift": True,
            "reason": "Unknown identity"
        }

    action = plan.get("action")

    # --- Check allowed actions ---
    if action not in contract.get("allowed_actions", []):
        return {
            "drift": True,
            "reason": f"Action '{action}' not allowed for {identity}"
        }

    # --- Check parameter constraints ---
    constraints = contract.get("constraints", {})

    for param, rules in constraints.items():
        value = plan.get(param)

        if value is None:
            continue  # Parameter not present in plan

        # Check max
        if "max" in rules and value > rules["max"]:
            return {
                "drift": True,
                "reason": f"{param} exceeds maximum limit for {identity}"
            }

        # Check min
        if "min" in rules and value < rules["min"]:
            return {
                "drift": True,
                "reason": f"{param} below minimum limit for {identity}"
            }

    return {
        "drift": False,
        "reason": "Within contract"
    }


def enforce_contract(identity: str, plan: dict):
    """
    Policy Decision Point (PDP).
    Calls detect_drift and returns allow/block decision.
    """

    result = detect_drift(identity, plan)

    if result["drift"]:
        return {
            "allowed": False,
            "reason": result["reason"]
        }

    return {
        "allowed": True,
        "reason": "Execution permitted"
    }