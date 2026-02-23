import time

def log_drift(identity, plan, pdp_result):
    drift_occurred = not pdp_result.get("allowed", True)

    log_entry = {
        "timestamp": time.time(),
        "identity": identity,
        "plan": plan,
        "drift": drift_occurred
    }

    print("DRIFT LOG:", log_entry)

    return drift_occurred