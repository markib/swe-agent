
from swe_agent.tools import PytestRunner, RuffTool, MyPyTool


class ExecutionService:
    def __init__(self) -> None:
        self.pytest = PytestRunner()
        self.ruff = RuffTool()
        self.mypy = MyPyTool()

    def run_tests(self) -> tuple[bool, str]:
        return self.pytest.run_tests()

    def lint(self) -> tuple[bool, str]:
        return self.ruff.run()

    def typecheck(self) -> tuple[bool, str]:
        return self.mypy.run()