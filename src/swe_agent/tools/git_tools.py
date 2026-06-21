import subprocess


class GitTool:
    def status(self) -> str:
        return subprocess.run(["git", "status"], capture_output=True, text=True).stdout

    def diff(self) -> str:
        return subprocess.run(["git", "diff"], capture_output=True, text=True).stdout

    def add(self, path: str = ".") -> None:
        subprocess.run(["git", "add", path])

    def commit(self, message: str) -> None:
        subprocess.run(["git", "commit", "-m", message])