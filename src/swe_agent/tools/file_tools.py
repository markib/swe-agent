from pathlib import Path


class FileTool:
    def __init__(self, root: str = "."):
        self.root = Path(root).resolve()

    # -----------------------
    # SAFE PATH HANDLING
    # -----------------------
    def _resolve(self, path: str) -> Path:
        full_path = (self.root / path).resolve()

        if not str(full_path).startswith(str(self.root)):
            raise ValueError(f"Path escape detected: {path}")

        return full_path

    # -----------------------
    # READ FILE
    # -----------------------
    def read_file(self, path: str) -> str:
        p = self._resolve(path)
        return p.read_text(encoding="utf-8")

    # -----------------------
    # WRITE FILE
    # -----------------------
    def write_file(self, path: str, content: str, overwrite: bool = True) -> None:
        p = self._resolve(path)

        p.parent.mkdir(parents=True, exist_ok=True)

        if p.exists() and not overwrite:
            raise FileExistsError(f"File exists: {path}")

        p.write_text(content, encoding="utf-8")

    # -----------------------
    # LIST FILES
    # -----------------------
    def list_files(self, root: str = ".") -> list[str]:
        base = self._resolve(root)
        return [str(p.relative_to(self.root)) for p in base.rglob("*") if p.is_file()]