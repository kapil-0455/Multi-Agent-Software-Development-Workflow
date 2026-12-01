import pytest

from orchestration.states import State
from orchestration.transitions import transition


def test_plan_moves_to_human_review():
    transition(State.PLAN_READY, State.PLAN_REVIEW)


def test_cannot_implement_before_plan_is_approved():
    with pytest.raises(ValueError, match="Invalid workflow transition"):
        transition(State.PLAN_READY, State.IMPLEMENTATION)


def test_approved_workflow_can_be_marked_merged():
    transition(State.APPROVED, State.MERGED)
