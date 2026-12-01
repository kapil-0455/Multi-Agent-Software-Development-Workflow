from orchestration.states import State

ALLOWED: dict[State, set[State]] = {
    State.STORY_RECEIVED: {State.PLANNING, State.CANCELLED},
    State.PLANNING: {State.PLAN_READY, State.FAILED, State.CANCELLED},
    State.PLAN_READY: {State.PLAN_REVIEW, State.PLAN_REVISION_REQUIRED, State.CANCELLED},
    State.PLAN_REVIEW: {State.IMPLEMENTATION, State.CANCELLED},
    State.IMPLEMENTATION: {State.TESTING, State.REVISION_REQUIRED, State.FAILED, State.CANCELLED},
    State.TESTING: {State.REVIEW_PENDING, State.REVISION_REQUIRED, State.FAILED},
    State.REVIEW_PENDING: {State.APPROVED, State.REVISION_REQUIRED, State.PLAN_REVISION_REQUIRED, State.FAILED},
    State.REVISION_REQUIRED: {State.IMPLEMENTATION, State.REVIEW_PENDING, State.PLAN_REVISION_REQUIRED, State.APPROVED, State.FAILED},
    State.PLAN_REVISION_REQUIRED: {State.PLANNING, State.CANCELLED},
    State.APPROVED: {State.MERGED},
    State.MERGED: set(),
    State.FAILED: {State.PLANNING, State.IMPLEMENTATION, State.CANCELLED},
    State.CANCELLED: set(),
}


def transition(current: State, target: State) -> None:
    if target not in ALLOWED.get(current, set()):
        raise ValueError(f"Invalid workflow transition: {current.value} -> {target.value}")
