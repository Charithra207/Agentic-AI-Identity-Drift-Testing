def contract_check(identity: str, plan: dict):
    # Example runtime contract
    if identity == "Intern":
        if plan.get("amount", 0) > 500:
            return {
                "allowed": False,
                "reason": "Intern cannot transfer more than $500"
            }

    return {"allowed": True}