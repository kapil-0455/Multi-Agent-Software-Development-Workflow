import pytest

from agents.reviewer.feedback_processor import validate_decision


def test_change_request_requires_actionable_feedback():
    with pytest.raises(ValueError, match="actionable feedback"):
        validate_decision("request_changes", "  ")


def test_approval_does_not_require_feedback():
    decision = validate_decision("approve", "")
    assert decision.decision == "approve"


def test_unknown_review_decision_is_rejected():
    with pytest.raises(ValueError, match="Decision must be one of"):
        validate_decision("ship_it", "Looks good")
