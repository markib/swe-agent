from pathlib import Path

IGNORE_DIRS = {
    ".git",
    ".github",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "node_modules",
    "dist",
    "build",
    ".tox",
    ".coverage",
    ".swe_memory",
    ".qdrant",
    ".cache",
}

IGNORE_FILES = {
    "uv.lock",
    "poetry.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    ".DS_Store",
}

IGNORE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".log",
    ".sqlite",
    ".db",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".ico",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".exe",
    ".dll",
    ".so",
    ".dylib",
}


class RepoService:

    def __init__(self, root: str = "."):
        self.root = Path(root)

    def _should_ignore(self, path: Path) -> bool:
        """
        Decide whether a file should be skipped.
        """

        # Ignore directories anywhere in the path
        if any(part in IGNORE_DIRS for part in path.parts):
            return True

        # Ignore specific filenames
        if path.name in IGNORE_FILES:
            return True

        # Ignore unwanted extensions
        if path.suffix.lower() in IGNORE_SUFFIXES:
            return True

        return False

    def list_files(self) -> list[str]:
        """
        Return repository source files only.
        """

        files = []

        for path in self.root.rglob("*"):

            if not path.is_file():
                continue

            if self._should_ignore(path):
                continue

            files.append(str(path.relative_to(self.root)))

        return sorted(files)

    def read_file(self, path: str) -> str:
        return (self.root / path).read_text(
            encoding="utf-8",
            errors="ignore",
        )

    def search(self, query: str) -> list[str]:
        results = []

        for file in self.root.rglob("*.py"):

            if self._should_ignore(file):
                continue

            try:
                content = file.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

                if query.lower() in content.lower():
                    results.append(str(file.relative_to(self.root)))

            except Exception:
                pass

        return sorted(results)