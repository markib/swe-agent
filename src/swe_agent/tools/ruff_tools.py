import subprocess
from dataclasses import dataclass


@dataclass
class RuffResult:
    success: bool
    output: str


class RuffTool:
    def run(self) -> tuple[bool, str]:
        result = subprocess.run(
            ["ruff", "check", "."],
            capture_output=True,
            text=True
        )

        return result.returncode == 0, result.stdout + result.stderr