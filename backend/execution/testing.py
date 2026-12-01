import shutil
import subprocess
from threading import Thread

from execution.sandbox import docker_command
from execution.terminal import project_path


def run_tests(workflow_id: str) -> dict:
    if not shutil.which("docker"):
        return {"status": "not_configured", "passed": False, "message": "Docker is unavailable; generated code was not executed on the API host."}
    project = project_path(workflow_id)
    if not project.exists():
        return {"status": "not_configured", "passed": False, "message": "No generated workspace is available for isolated testing."}
    command = docker_command(project) + ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        outputs = [bytearray(), bytearray()]

        def drain(stream, buffer: bytearray) -> None:
            while chunk := stream.read(4096):
                if len(buffer) < 8000:
                    buffer.extend(chunk[: 8000 - len(buffer)])

        readers = [Thread(target=drain, args=(process.stdout, outputs[0])), Thread(target=drain, args=(process.stderr, outputs[1]))]
        for reader in readers:
            reader.start()
        try:
            exit_code = process.wait(timeout=180)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            return {"status": "failed", "passed": False, "message": "Isolated test run timed out after 180 seconds."}
        finally:
            for reader in readers:
                reader.join()
    except OSError:
        return {"status": "not_configured", "passed": False, "message": "Docker could not be started; generated code was not run on the API host."}
    stdout, stderr = (part.decode("utf-8", errors="replace") for part in outputs)
    return {"status": "passed" if exit_code == 0 else "failed", "passed": exit_code == 0,
            "exit_code": exit_code, "stdout": stdout, "stderr": stderr}
