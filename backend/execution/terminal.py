from pathlib import Path

from config import settings


def project_path(workflow_id: str) -> Path:
    root = Path(settings.workspace_root).resolve()
    target = (root / workflow_id).resolve()
    if root not in target.parents:
        raise ValueError("Invalid project workspace path.")
    return target
