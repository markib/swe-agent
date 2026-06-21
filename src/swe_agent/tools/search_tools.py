import subprocess


class SearchTool:
    def grep(self, query: str) -> str:
        result = subprocess.run(
            ["rg", query],
            capture_output=True,
            text=True
        )

        return result.stdout