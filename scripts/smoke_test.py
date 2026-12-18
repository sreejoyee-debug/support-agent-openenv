"""Scripted (no-LLM) run of all three tasks against a running server.
Usage: python scripts/smoke_test.py [base_url]   (default http://localhost:3000)
Expect every task to print 1.0."""
import sys, requests

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000").rstrip("/")
PLANS = {
    "task_easy": [("search_kb", {"query": "password reset"}),
                  ("reply", {"message": "Reset here: https://example.com/reset"}), ("resolve", {})],
    "task_medium": [("get_order", {"order_id": "order_999"}), ("search_kb", {"query": "refund policy"}),
                    ("reply", {"message": "Unfortunately this order is outside our 30 day window, so it is not eligible."}),
                    ("resolve", {})],
    "task_hard": [("search_kb", {"query": "technical support"}),
                  ("reply", {"message": "Please send your OS version and error logs."}), ("resolve", {})],
}
scores = {}
for tid, plan in PLANS.items():
    requests.post(f"{BASE}/reset", json={"task_id": tid}, timeout=30).raise_for_status()
    for a, p in plan:
        requests.post(f"{BASE}/step", json={"action_type": a, "parameters": p}, timeout=30).raise_for_status()
    scores[tid] = requests.post(f"{BASE}/grade", timeout=30).json()["score"]
    print(f"{tid}: {scores[tid]}")
sys.exit(0 if all(v == 1.0 for v in scores.values()) else 1)
