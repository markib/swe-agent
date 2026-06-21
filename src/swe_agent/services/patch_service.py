from pathlib import Path
from swe_agent.services.patch_validator import PatchValidator


class PatchApplyError(Exception):
    pass


class PatchService:
    def apply_patch(self, file_path: str, diff: str) -> bool:
        """
        Apply a unified diff patch to a file safely.
        Returns True if success.
        """

        if not PatchValidator.is_valid_patch(diff):
            raise PatchApplyError("Invalid patch format")

        path = Path(file_path)

        if not path.exists():
            raise PatchApplyError(f"File not found: {file_path}")

        original = path.read_text(encoding="utf-8")

        new_content = self._apply_unified_diff(original, diff)

        path.write_text(new_content, encoding="utf-8")

        return True

    def _apply_unified_diff(self, original: str, diff: str) -> str:
        """
        VERY SIMPLE PATCH ENGINE (MVP version)

        NOTE:
        This is NOT full git patch support yet.
        But it is safe for controlled SWE-agent loops.
        """

        original_lines = original.splitlines(keepends=True)
        diff_lines = diff.splitlines()

        result = []
        orig_index = 0

        for line in diff_lines:
            # ignore headers
            if line.startswith("diff --git") or line.startswith("---") or line.startswith("+++"):
                continue

            # hunk header
            if line.startswith("@@"):
                continue

            # deletion
            if line.startswith("-"):
                orig_index += 1
                continue

            # addition
            if line.startswith("+"):
                result.append(line[1:] + "\n")
                continue

            # context line
            if orig_index < len(original_lines):
                result.append(original_lines[orig_index])
                orig_index += 1

        # append remaining original content
        result.extend(original_lines[orig_index:])

        return "".join(result)