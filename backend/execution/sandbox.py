"""Runs generated project code in a constrained Docker container (never on the API host)."""
from pathlib import Path


def docker_command(project: Path, image: str = "multi-agent-workflow-sandbox:latest") -> list[str]:
    return [
        "docker", "run", "--pull=never", "--rm", "--network=none", "--read-only",
        "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=128",
        "--memory=512m", "--cpus=1", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--mount", f"type=bind,src={project.resolve()},dst=/workspace,readonly",
        "--workdir", "/workspace", image,
    ]
