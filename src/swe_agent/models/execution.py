from pydantic import BaseModel


class ExecutionResult(BaseModel):
    issue: str
    root_cause: str = ""
    files_changed: list[str] = []
    tests_passed: bool = False
    lint_passed: bool = False
    typecheck_passed: bool = False

    test_output: str = ""
    lint_output: str = ""
    typecheck_output: str = ""
    plan: str = ""
    patch_summary: str = ""