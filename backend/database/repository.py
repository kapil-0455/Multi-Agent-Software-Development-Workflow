from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Workflow


def get_workflow(db: Session, workflow_id: str) -> Workflow | None:
    return db.get(Workflow, workflow_id)


def list_workflows(db: Session) -> list[Workflow]:
    return list(db.scalars(select(Workflow).order_by(Workflow.updated_at.desc())).all())
