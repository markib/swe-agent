from pydantic import BaseModel


class ExecutionResult(BaseModel):
    tests_passed: bool = False
    lint_passed: bool = False
    typecheck_passed: bool = False

    test_output: str = ""
    lint_output: str = ""
    typecheck_output: str = ""