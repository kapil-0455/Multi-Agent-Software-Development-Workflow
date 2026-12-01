import pytest

from agents.coder.tools import write_generated_files
from config import settings


def test_generated_file_is_written_under_workflow_root(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "workspace_root", str(tmp_path))
    paths = write_generated_files("wf-1", [{"path": "src/app.py", "content": "print('hi')"}])
    assert paths == ["src/app.py"]
    assert (tmp_path / "wf-1" / "src" / "app.py").read_text() == "print('hi')"


def test_path_traversal_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "workspace_root", str(tmp_path))
    with pytest.raises(ValueError, match="Unsafe generated path"):
        write_generated_files("wf-1", [{"path": "../outside.txt", "content": "no"}])


def test_environment_file_cannot_be_generated(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "workspace_root", str(tmp_path))
    with pytest.raises(ValueError, match="Protected generated path"):
        write_generated_files("wf-1", [{"path": ".env", "content": "SECRET=x"}])
