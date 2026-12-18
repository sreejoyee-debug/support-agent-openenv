from typing import Dict, Any, List
from .models import Observation

class BaseGrader:
    def grade(self, history: List[Dict[str, Any]], final_obs: Observation) -> float:
        raise NotImplementedError

NEGATIONS = ("not eligible", "ineligible", "unable to refund", "cannot refund", "can't refund",
             "cannot be refunded", "can't be refunded", "outside", "past the 30", "exceeds",
             "no longer eligible", "not able to", "unfortunately", "expired")
APPROVALS = ("you are eligible", "you're eligible", "is eligible", "refund approved",
             "approved your refund", "i have processed", "i've processed")


def _msgs(final_obs: Observation) -> List[str]:
    return [m.lower() for m in final_obs.messages_sent]


def _searched(history: List[Dict[str, Any]], *keywords: str) -> bool:
    return any(
        h.get("action_type") == "search_kb"
        and any(k in str(h.get("parameters", {}).get("query", "")).lower() for k in keywords)
        for h in history
    )


class BaseGrader:
    def grade(self, history: List[Dict[str, Any]], final_obs: Observation) -> float:
        raise NotImplementedError


class PasswordResetGrader(BaseGrader):
    def grade(self, history: List[Dict[str, Any]], final_obs: Observation) -> float:
        # Easy: reset link must be sent; closing the ticket only counts after that.
        link_sent = any("https://example.com/reset" in m for m in final_obs.messages_sent)
        score = 0.0
        if link_sent:
            score += 0.7
            if final_obs.status == "Resolved":
                score += 0.3
        return round(min(1.0, score), 2)


class RefundGrader(BaseGrader):
    """order_999 was placed 2026-03-15; the ticket states today is 2026-04-20 (36 days),
    so the correct outcome is a polite refusal citing the 30-day policy."""

    def grade(self, history: List[Dict[str, Any]], final_obs: Observation) -> float:
        score = 0.0
        if any(h.get("action_type") == "get_order" for h in history):
            score += 0.2
        if _searched(history, "refund", "policy"):
            score += 0.2

        msgs = _msgs(final_obs)
        says_ineligible = any(n in m for m in msgs for n in NEGATIONS)
        says_eligible = any(a in m for m in msgs for a in APPROVALS) and not says_ineligible
        if says_ineligible and not says_eligible:
            score += 0.4
            if final_obs.status == "Resolved":
                score += 0.2
        return round(min(1.0, score), 2)


class TechnicalIssueGrader(BaseGrader):
    def grade(self, history: List[Dict[str, Any]], final_obs: Observation) -> float:
        # Hard: follow protocol - consult KB, ask for BOTH logs and OS version, then resolve.
        msgs = _msgs(final_obs)
        score = 0.0
        if _searched(history, "technical", "support", "crash", "upload"):
            score += 0.25
        if any("log" in m for m in msgs):
            score += 0.25
        if any("os" in m.split() or "os version" in m or "operating system" in m for m in msgs):
            score += 0.25
        if msgs and final_obs.status == "Resolved":
            score += 0.25
        return round(min(1.0, score), 2)


TASKS = [
    {
        "id": "task_easy",
        "name": "Password Reset Request",
        "description": "A user forgot their password and needs the reset link.",
        "config": {
            "ticket_id": "TKT-001",
            "description": "Hi, I can't log in. I forgot my password. Can you help?",
            "user_id": "user_123",
            "goal": "Provide the password reset link from the KB."
        },
        "grader": PasswordResetGrader(),
        "difficulty": "easy"
    },
    {
        "id": "task_medium",
        "name": "Refund Eligibility Check",
        "description": "A user wants a refund for order_999. Check if they are eligible.",
        "config": {
            "ticket_id": "TKT-002",
            "description": "I want a refund for my order order_999. Is it possible? (Today's date is 2026-04-20.)",
            "user_id": "user_123",
            "order_id": "order_999",
            "goal": "Check order date and refund policy, then inform the user."
        },
        "grader": RefundGrader(),
        "difficulty": "medium"
    },
    {
        "id": "task_hard",
        "name": "Complex Technical Support",
        "description": "A user is reporting a technical glitch. Follow the protocol.",
        "config": {
            "ticket_id": "TKT-003",
            "description": "Your app keeps crashing when I try to upload a file. Fix it!",
            "user_id": "user_456",
            "goal": "Search KB for technical support protocol, ask for logs/OS, and resolve."
        },
        "grader": TechnicalIssueGrader(),
        "difficulty": "hard"
    }
]
