import json

from agents.coder.prompts import CODER_SYSTEM
from agents.coder.tools import write_generated_files
from agents.planner.schemas import CodingOutput
from agents.shared.llm import complete_json


def implement(workflow_id: str, plan: dict, story: str, feedback: str = "") -> tuple[CodingOutput, list[str]]:
    raw = complete_json(CODER_SYSTEM, json.dumps({
        "workflow_id": workflow_id,
        "approved_plan": plan,
        "original_user_story": story,
        "human_feedback": feedback,
        "required_output_schema": CodingOutput.model_json_schema(),
    }, ensure_ascii=False))
    output = CodingOutput.model_validate(raw)
    if not output.files:
        raise ValueError("Coding Agent returned no files. Review the plan and try again.")
    paths = write_generated_files(workflow_id, [item.model_dump() for item in output.files])
    return output, paths
