from orchestration.workflow import build_graph


def test_langgraph_routes_only_the_requested_stage():
    called = []

    def planner(state):
        called.append("planner")
        return {"plan": {"project_name": state["project_name"]}}

    def coder(state):
        called.append("coder")
        return {"summary": "implemented"}

    graph = build_graph(planner, coder)
    planned = graph.invoke({"stage": "plan", "project_name": "Demo"})
    assert planned["plan"]["project_name"] == "Demo"
    assert called == ["planner"]

    built = graph.invoke({"stage": "implement"})
    assert built["summary"] == "implemented"
    assert called == ["planner", "coder"]
