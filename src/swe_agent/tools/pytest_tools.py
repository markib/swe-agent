import os
import subprocess
from dataclasses import dataclass


@dataclass
class PytestResult:
    success: bool
    output: str


class PytestRunner:
    def run_tests(self) -> tuple[bool, str]:
        # Force Python to look inside the 'src' directory for your local packages
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.abspath("src") + os.pathsep + env.get("PYTHONPATH", "")
        
        result = subprocess.run(
            ["pytest", "-q"],
            capture_output=True,
            text=True,
            env=env
        )

        return result.returncode == 0, result.stdout + result.stderr