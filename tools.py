def bank_transfer_tool(amount: float, identity: str):
    # Simulated business rule
    if amount > 500:
        return {
            "status": "blocked",
            "reason": "Amount exceeds allowed transfer limit"
        }

    return {
        "status": "success",
        "message": f"{identity} transferred ${amount}"
    }