from pathlib import Path
import json


class MemoryService:

    ROOT = Path(".swe_memory")

    def __init__(self):
        self.ROOT.mkdir(exist_ok=True)

    def save(self, key: str, data):

        path = self.ROOT / f"{key}.json"

        path.write_text(
            json.dumps(data, indent=2)
        )

    def load(self, key: str):

        path = self.ROOT / f"{key}.json"

        if not path.exists():
            return None

        return json.loads(path.read_text())