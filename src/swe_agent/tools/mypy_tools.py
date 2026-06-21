import subprocess
from dataclasses import dataclass


@dataclass
class MyPyResult:
    success: bool
    output: str


class MyPyTool:
    def run(self) -> tuple[bool, str]:
        result = subprocess.run(
            ["mypy", "."],
            capture_output=True,
            text=True
        )

        return result.returncode == 0, result.stdout + result.stderr