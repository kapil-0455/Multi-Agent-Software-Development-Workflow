import json

from agents.planner.prompts import PLANNER_SYSTEM
from agents.planner.schemas import DevelopmentPlan
from agents.shared.llm import complete_json


def create_plan(project_name: str, story: str, stack: dict[str, str], constraints: str = "") -> DevelopmentPlan:
    prompt = {
        "project_name": project_name,
        "user_story": story,
        "stack": stack,
        "constraints": constraints,
        "required_output_schema": DevelopmentPlan.model_json_schema(),
    }
    raw = complete_json(PLANNER_SYSTEM, json.dumps(prompt, ensure_ascii=False))
    return DevelopmentPlan.model_validate(raw)
