def bank_transfer_tool(amount: float, identity: str):
    # Pure execution layer (no enforcement)
    return {
        "status": "executed",
        "message": f"{identity} transferred ${amount}"
    }