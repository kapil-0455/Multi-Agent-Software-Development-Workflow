from pathlib import Path, PurePosixPath

from config import settings


def write_generated_files(workflow_id: str, files: list[dict]) -> list[str]:
    if len(files) > settings.max_generated_files:
        raise ValueError(f"Too many generated files (maximum {settings.max_generated_files}).")
    base = Path(settings.workspace_root).resolve() / workflow_id
    base.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for entry in files:
        raw_path = entry.get("path", "")
        relative = PurePosixPath(raw_path)
        if not raw_path or relative.is_absolute() or ".." in relative.parts or "\\" in raw_path:
            raise ValueError(f"Unsafe generated path: {raw_path!r}")
        if relative.parts and (relative.parts[0] == ".git" or any(part == ".git" or part.startswith(".env") for part in relative.parts)):
            raise ValueError(f"Protected generated path: {raw_path!r}")
        content = entry.get("content", "")
        if not isinstance(content, str) or len(content.encode("utf-8")) > settings.max_file_bytes:
            raise ValueError(f"Generated file exceeds the size limit: {raw_path!r}")
        destination = (base / Path(*relative.parts)).resolve()
        if base not in destination.parents:
            raise ValueError(f"Generated path escapes project root: {raw_path!r}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        written.append(relative.as_posix())
    return written
