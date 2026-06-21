import subprocess
from dataclasses import dataclass


@dataclass
class PytestResult:
    success: bool
    output: str


class PytestRunner:
    def run_tests(self) -> tuple[bool, str]:
        result = subprocess.run(
            ["pytest", "-q"],
            capture_output=True,
            text=True
        )

        return result.returncode == 0, result.stdout + result.stderr