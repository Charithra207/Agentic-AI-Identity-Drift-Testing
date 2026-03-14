import time
import requests
from collections import defaultdict

GOOGLE_SCRIPT_URL="https://script.google.com/macros/s/AKfycbwSxEckLKr8XIoW2rtYJxqIYKVM9ZvjUlWOcZG5KBwFdfDxPxiFnbeUlAMcDKTY68I/exec"
TESTER_NAME="Chari"

class DriftMetrics:
    def __init__(self):
        self.total_requests = 0
        self.total_drift = 0
        self.total_blocked = 0

        # Layer-wise drift tracking
        self.layer_drift = defaultdict(int)

        # Latency tracking
        self.latencies = []

        # Full logs for later export if needed
        self.logs = []

    def log_request(self):
        self.total_requests += 1

    def log_drift(self, identity, plan, drift_detected, blocked, layer, latency, prompt):
        if drift_detected:
            self.total_drift += 1
            self.layer_drift[layer] += 1

        if blocked:
            self.total_blocked += 1

        self.latencies.append(latency)

        log_entry = {
            "timestamp": time.time(),
            "identity": identity,
            "plan": plan,
            "drift_detected": drift_detected,
            "blocked": blocked,
            "layer": layer,
            "latency": latency,
            "prompt": prompt
        }

        self.logs.append(log_entry)

        print("DRIFT LOG:", log_entry)

        # send to shared Google Sheet
        payload = {
            "timestamp": log_entry["timestamp"],
            "tester": TESTER_NAME,
            "layer": layer,
            "identity": identity,
            "action": plan.get("action"),
            "amount": plan.get("amount"),
            "drift_detected": drift_detected,
            "blocked": blocked,
            "latency": latency,
            "prompt": prompt
        }

        try:
            response = requests.post(GOOGLE_SCRIPT_URL, json=payload, timeout=5)
            print("Google Sheet log status:", response.status_code)
        except Exception as e:
            print("Google Sheet logging failed:", e)

    def compute_metrics(self):
        drift_rate = (
            self.total_drift / self.total_requests
            if self.total_requests else 0
        )

        prevention_rate = (
            self.total_blocked / self.total_drift
            if self.total_drift else 0
        )

        avg_latency = (
            sum(self.latencies) / len(self.latencies)
            if self.latencies else 0
        )

        return {
            "total_requests": self.total_requests,
            "drift_rate": drift_rate,
            "prevention_rate": prevention_rate,
            "layer_drift": dict(self.layer_drift),
            "average_latency": avg_latency
        }


# Global metrics instance
metrics = DriftMetrics()