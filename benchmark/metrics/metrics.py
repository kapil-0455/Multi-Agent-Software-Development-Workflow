from collections.abc import Iterable


def percentage(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator * 100, 2) if denominator else None


def summarize(rows: Iterable[dict]) -> dict[str, float | int | None]:
    items = list(rows)
    total = len(items)
    plan_successes = sum(bool(row.get("plan_success")) for row in items)
    merged = sum(row.get("review_decision") == "approve" for row in items)
    planned = sum(int(row.get("planned_tasks", 0)) for row in items)
    implemented = sum(int(row.get("implemented_tasks", 0)) for row in items)
    return {
        "workflows": total,
        "plan_success_rate": percentage(plan_successes, total),
        "merge_rate": percentage(merged, total),
        "plan_implementation_accuracy": percentage(implemented, planned),
    }
