from typing import TypedDict
from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict, total=False):
    stage: str
    workflow_id: str
    project_name: str
    story: str
    stack: dict[str, str]
    constraints: str
    plan: dict
    feedback: str
    files: list[dict]
    summary: str


def build_graph(planner, coder):
    """Build the sequential planner -> coder graph; human approval is an API checkpoint."""
    graph = StateGraph(AgentState)
    graph.add_node("planner", planner)
    graph.add_node("coder", coder)
    graph.add_conditional_edges(START, lambda state: state["stage"], {"plan": "planner", "implement": "coder"})
    graph.add_edge("planner", END)
    graph.add_edge("coder", END)
    return graph.compile()


def run_planning_stage(workflow_id: str, project_name: str, story: str, stack: dict[str, str], constraints: str):
    from agents.planner.agent import create_plan

    def planner(state: AgentState) -> AgentState:
        plan = create_plan(state["project_name"], state["story"], state["stack"], state.get("constraints", ""))
        return {"plan": plan.model_dump(mode="json")}

    graph = build_graph(planner, lambda _: {})
    return graph.invoke({"stage": "plan", "workflow_id": workflow_id, "project_name": project_name, "story": story, "stack": stack, "constraints": constraints})["plan"]


def run_implementation_stage(workflow_id: str, plan: dict, story: str, feedback: str):
    from agents.coder.agent import implement

    def coder(state: AgentState) -> AgentState:
        output, paths = implement(state["workflow_id"], state["plan"], state["story"], state.get("feedback", ""))
        return {"summary": output.summary, "files": [{"path": path} for path in paths]}

    graph = build_graph(lambda _: {}, coder)
    return graph.invoke({"stage": "implement", "workflow_id": workflow_id, "plan": plan, "story": story, "feedback": feedback})
