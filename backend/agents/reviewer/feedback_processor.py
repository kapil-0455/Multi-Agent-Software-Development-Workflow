from pydantic import BaseModel


class ReviewDecision(BaseModel):
    decision: str
    feedback: str = ""


def validate_decision(decision: str, feedback: str) -> ReviewDecision:
    allowed = {"approve", "request_changes", "reject", "revise_plan"}
    if decision not in allowed:
        raise ValueError(f"Decision must be one of: {', '.join(sorted(allowed))}.")
    if decision != "approve" and not feedback.strip():
        raise ValueError("Please include actionable feedback for this decision.")
    return ReviewDecision(decision=decision, feedback=feedback.strip())
