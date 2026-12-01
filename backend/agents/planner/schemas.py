from pydantic import BaseModel, Field


class Task(BaseModel):
    id: str
    name: str
    description: str
    dependencies: list[str] = []
    acceptance_criteria: list[str] = []


class DevelopmentPlan(BaseModel):
    project_name: str
    summary: str
    requirements: dict[str, list[str]]
    stack: dict[str, str]
    architecture: dict[str, object]
    data_model: list[dict[str, object]] = []
    api_design: list[dict[str, object]] = []
    file_structure: list[str] = []
    tasks: list[Task] = []
    testing_strategy: dict[str, object] = {}
    edge_cases: list[str] = []
    acceptance_criteria: list[str] = []


class GeneratedFile(BaseModel):
    path: str
    content: str


class CodingOutput(BaseModel):
    summary: str
    files: list[GeneratedFile] = Field(default_factory=list)
