from pathlib import Path


class RepoService:
    def __init__(self, root: str = "."):
        self.root = Path(root)

    def list_files(self) -> list[str]:
        return [
            str(p)
            for p in self.root.rglob("*")
            if p.is_file() and ".venv" not in str(p)
        ]

    def read_file(self, path: str) -> str:
        return (self.root / path).read_text(encoding="utf-8")

    def search(self, query: str) -> list[str]:
        results = []

        for file in self.root.rglob("*.py"):
            try:
                content = file.read_text(encoding="utf-8")
                if query in content:
                    results.append(str(file))
            except Exception:
                pass

        return results