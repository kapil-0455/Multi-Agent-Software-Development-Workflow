from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from agents.reviewer.feedback_processor import validate_decision
from api.schemas.workflows import DecisionInput, WorkflowCreate, WorkflowOutput
from database.models import Review, SessionLocal, Workflow, WorkflowEvent
from database.repository import get_workflow as fetch_workflow, list_workflows as list_all_workflows
from execution.testing import run_tests
from orchestration.states import State
from orchestration.transitions import transition
from orchestration.workflow import run_implementation_stage, run_planning_stage
from execution.terminal import project_path

router = APIRouter(prefix="/workflows", tags=["workflows"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def load_workflow(workflow_id: str, db: Session) -> Workflow:
    workflow = fetch_workflow(db, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    return workflow


def set_state(workflow: Workflow, to_state: State, actor: str, details: dict, db: Session) -> None:
    previous = State(workflow.state)
    transition(previous, to_state)
    workflow.state = to_state.value
    db.add(WorkflowEvent(workflow_id=workflow.id, from_state=previous.value, to_state=to_state.value, actor=actor, details=details))


@router.get("", response_model=list[WorkflowOutput])
def list_workflows(db: Session = Depends(get_db)):
    return list_all_workflows(db)


@router.post("", response_model=WorkflowOutput, status_code=201)
def create_workflow(payload: WorkflowCreate, db: Session = Depends(get_db)):
    workflow = Workflow(id=str(uuid4()), project_name=payload.project_name, story=payload.story, stack=payload.stack, constraints=payload.constraints)
    db.add(workflow)
    db.flush()
    db.add(WorkflowEvent(workflow_id=workflow.id, from_state=None, to_state=State.STORY_RECEIVED.value, actor="user", details={"project_name": workflow.project_name}))
    db.commit()
    db.refresh(workflow)
    return workflow


@router.get("/{workflow_id}", response_model=WorkflowOutput)
def get_workflow(workflow_id: str, db: Session = Depends(get_db)):
    return load_workflow(workflow_id, db)


@router.post("/{workflow_id}/plan", response_model=WorkflowOutput)
def generate_plan(workflow_id: str, db: Session = Depends(get_db)):
    workflow = load_workflow(workflow_id, db)
    if workflow.state not in {State.STORY_RECEIVED.value, State.PLAN_REVISION_REQUIRED.value, State.FAILED.value}:
        raise HTTPException(status_code=409, detail="A plan can only be generated for a new story or requested plan revision.")
    set_state(workflow, State.PLANNING, "planner", {}, db)
    db.commit()
    try:
        constraints = workflow.constraints + ("\nReviewer feedback: " + workflow.feedback if workflow.feedback else "")
        workflow.plan = run_planning_stage(workflow.id, workflow.project_name, workflow.story, workflow.stack, constraints)
        set_state(workflow, State.PLAN_READY, "planner", {"task_count": len(workflow.plan.get("tasks", []))}, db)
        db.commit()
    except Exception as exc:
        workflow.state = State.FAILED.value
        db.add(WorkflowEvent(workflow_id=workflow.id, from_state=State.PLANNING.value, to_state=State.FAILED.value, actor="planner", details={"error": str(exc)[:500]}))
        db.commit()
        raise HTTPException(status_code=502, detail=f"Planner failed: {exc}") from exc
    db.refresh(workflow)
    return workflow


@router.post("/{workflow_id}/plan-decision", response_model=WorkflowOutput)
def decide_plan(workflow_id: str, payload: DecisionInput, db: Session = Depends(get_db)):
    workflow = load_workflow(workflow_id, db)
    if workflow.state != State.PLAN_READY.value:
        raise HTTPException(status_code=409, detail="The plan must be ready for review first.")
    if payload.decision not in {"approve", "request_changes", "reject"}:
        raise HTTPException(status_code=422, detail="Plan decision must be approve, request_changes, or reject.")
    if payload.decision != "approve" and not payload.feedback.strip():
        raise HTTPException(status_code=422, detail="Please include feedback with this decision.")
    target = {"approve": State.PLAN_REVIEW, "request_changes": State.PLAN_REVISION_REQUIRED, "reject": State.CANCELLED}[payload.decision]
    workflow.feedback = payload.feedback.strip()
    db.add(Review(workflow_id=workflow.id, decision="plan_" + payload.decision, feedback=workflow.feedback))
    set_state(workflow, target, "human", {"decision": payload.decision, "feedback": workflow.feedback}, db)
    if payload.decision == "approve":
        set_state(workflow, State.IMPLEMENTATION, "human", {"plan_approved": True}, db)
    db.commit()
    db.refresh(workflow)
    return workflow


@router.post("/{workflow_id}/implement", response_model=WorkflowOutput)
def implement_plan(workflow_id: str, db: Session = Depends(get_db)):
    workflow = load_workflow(workflow_id, db)
    if workflow.state == State.FAILED.value and workflow.plan:
        set_state(workflow, State.IMPLEMENTATION, "user", {"retry": True}, db)
        db.commit()
    if workflow.state != State.IMPLEMENTATION.value or not workflow.plan:
        raise HTTPException(status_code=409, detail="Approve a plan before implementation.")
    try:
        output = run_implementation_stage(workflow.id, workflow.plan, workflow.story, workflow.feedback)
        set_state(workflow, State.TESTING, "coder", {"summary": output.get("summary", ""), "files": [x["path"] for x in output.get("files", [])]}, db)
        db.commit()
        test_result = run_tests(workflow.id)
        if test_result.get("status") == "not_configured":
            next_state = State.REVIEW_PENDING
        elif test_result.get("passed"):
            next_state = State.REVIEW_PENDING
        else:
            next_state = State.REVISION_REQUIRED
        set_state(workflow, next_state, "test_runner", test_result, db)
        db.commit()
    except Exception as exc:
        workflow.state = State.FAILED.value
        db.add(WorkflowEvent(workflow_id=workflow.id, from_state=State.IMPLEMENTATION.value, to_state=State.FAILED.value, actor="coder", details={"error": str(exc)[:500]}))
        db.commit()
        raise HTTPException(status_code=502, detail=f"Implementation failed: {exc}") from exc
    db.refresh(workflow)
    return workflow


@router.get("/{workflow_id}/files")
def list_generated_files(workflow_id: str, db: Session = Depends(get_db)):
    load_workflow(workflow_id, db)
    root = project_path(workflow_id)
    if not root.exists():
        return {"files": []}
    result = []
    for file in root.rglob("*"):
        if not file.is_file() or any(part.startswith(".") for part in file.relative_to(root).parts):
            continue
        resolved = file.resolve()
        if root not in resolved.parents:
            continue
        result.append({"path": file.relative_to(root).as_posix(), "bytes": file.stat().st_size})
    return {"files": result[:200]}


@router.get("/{workflow_id}/files/{file_path:path}")
def read_generated_file(workflow_id: str, file_path: str, db: Session = Depends(get_db)):
    load_workflow(workflow_id, db)
    if not file_path or ".." in file_path.split("/") or file_path.startswith("/") or "\\" in file_path:
        raise HTTPException(status_code=400, detail="Invalid file path.")
    root = project_path(workflow_id)
    target = (root / file_path).resolve()
    if root not in target.parents or not target.is_file():
        raise HTTPException(status_code=404, detail="Generated file not found.")
    if target.stat().st_size > 500_000:
        raise HTTPException(status_code=413, detail="File is too large to preview.")
    try:
        content = target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=415, detail="This generated file cannot be previewed as text.") from exc
    return {"path": file_path, "content": content}


@router.post("/{workflow_id}/review", response_model=WorkflowOutput)
def submit_review(workflow_id: str, payload: DecisionInput, db: Session = Depends(get_db)):
    workflow = load_workflow(workflow_id, db)
    if workflow.state not in {State.REVIEW_PENDING.value, State.REVISION_REQUIRED.value}:
        raise HTTPException(status_code=409, detail="This workflow is not awaiting implementation review.")
    try:
        decision = validate_decision(payload.decision, payload.feedback)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if decision.decision == "request_changes" and workflow.iteration >= 3:
        raise HTTPException(status_code=409, detail="The MVP refinement limit has been reached.")
    workflow.feedback = decision.feedback
    db.add(Review(workflow_id=workflow.id, decision=decision.decision, feedback=decision.feedback))
    targets = {
        "approve": State.APPROVED,
        "request_changes": State.REVISION_REQUIRED if workflow.state == State.REVIEW_PENDING.value else State.IMPLEMENTATION,
        "reject": State.FAILED,
        "revise_plan": State.PLAN_REVISION_REQUIRED,
    }
    set_state(workflow, targets[decision.decision], "human", {"decision": decision.decision, "feedback": decision.feedback}, db)
    if decision.decision == "request_changes":
        workflow.iteration += 1
        set_state(workflow, State.IMPLEMENTATION, "human", {"iteration": workflow.iteration, "feedback": decision.feedback}, db)
    db.commit()
    db.refresh(workflow)
    return workflow
