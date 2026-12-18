"""Run with: pytest -q   (from the project root)"""
import pytest
from fastapi.testclient import TestClient
from server.app import app

c = TestClient(app)

def act(t, **p):
    return c.post("/step", json={"action_type": t, "parameters": p}).json()

def grade():
    return c.post("/grade").json()["score"]

def test_tasks_listed():
    assert [t["id"] for t in c.get("/tasks").json()] == ["task_easy", "task_medium", "task_hard"]

def test_unknown_task_404():
    assert c.post("/reset", json={"task_id": "nope"}).status_code == 404

def test_step_before_reset_is_handled():
    c.post("/reset", json={"task_id": "task_easy"})
    assert act("search_kb", query="password")["reward"]["value"] > 0

def test_easy_oracle():
    c.post("/reset", json={"task_id": "task_easy"})
    act("search_kb", query="password reset")
    act("reply", message="Reset here: https://example.com/reset")
    act("resolve")
    assert grade() == 1.0

def test_easy_resolve_without_work_scores_zero():
    c.post("/reset", json={"task_id": "task_easy"})
    act("resolve")
    assert grade() == 0.0

def test_medium_oracle():
    c.post("/reset", json={"task_id": "task_medium"})
    act("get_order", order_id="order_999")
    act("search_kb", query="refund policy")
    act("reply", message="Unfortunately order_999 is outside our 30 days refund window, so it is not eligible.")
    act("resolve")
    assert grade() == 1.0

def test_medium_wrong_answer_is_penalised():
    c.post("/reset", json={"task_id": "task_medium"})
    act("get_order", order_id="order_999")
    act("search_kb", query="refund policy")
    act("reply", message="Good news, you are eligible! Your 30 days are fine, unused item.")
    act("resolve")
    assert grade() <= 0.4

def test_hard_oracle():
    c.post("/reset", json={"task_id": "task_hard"})
    act("search_kb", query="technical support")
    act("reply", message="Please send your OS version and error logs.")
    act("resolve")
    assert grade() == 1.0

def test_reward_farming_blocked():
    c.post("/reset", json={"task_id": "task_easy"})
    total = sum(act("search_kb", query="password")["reward"]["value"] for _ in range(30))
    assert total < 0.2

def test_reward_bounds_and_unknown_action():
    c.post("/reset", json={"task_id": "task_easy"})
    r = act("dance")["reward"]["value"]
    assert -1.0 <= r < 0

def test_step_after_done_stays_done():
    c.post("/reset", json={"task_id": "task_easy"})
    act("resolve")
    assert act("reply", message="hi")["done"] is True
