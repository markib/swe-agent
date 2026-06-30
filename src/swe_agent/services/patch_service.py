# src/swe_agent/services/patch_service.py

import os
import re
from pathlib import Path
from typing import List, Optional, Tuple


class PatchApplyError(Exception):
    """Raised when patch application fails."""
    pass


class PatchService:
    def __init__(self):
        pass

    def apply_patch(self, file_path: str, diff_content: str) -> bool:
        """
        Apply a unified diff patch to a file safely.
        """
        # Basic validation
        if not diff_content or not diff_content.strip():
            raise PatchApplyError("Empty patch content")

        path = Path(file_path)

        # If file doesn't exist, create it with the patch content
        if not path.exists():
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                # If it's raw code, write it directly
                if "diff --git" not in diff_content and "@@" not in diff_content:
                    # This is raw code for a new file
                    clean_content = self._clean_raw_code(diff_content)
                    path.write_text(clean_content, encoding="utf-8")
                    return True
                else:
                    raise PatchApplyError(f"File not found: {file_path}")
            except Exception as e:
                raise PatchApplyError(f"Failed to create file {file_path}: {e}")

        original = path.read_text(encoding="utf-8")
        new_content = self._apply_unified_diff(diff_content, original)

        path.write_text(new_content, encoding="utf-8")
        return True

    def _clean_raw_code(self, code: str) -> str:
        """Clean raw code by removing markdown fences and extra whitespace."""
        # Remove markdown code fences
        code = re.sub(r'```python\n?', '', code)
        code = re.sub(r'```\n?', '', code)
        code = re.sub(r'```diff\n?', '', code)
        return code.strip()

    def _apply_unified_diff(self, diff_content: str, original_file: str) -> str:
        """
        Apply a unified diff to original file content.
        This is a simplified but working implementation.
        """
        # If it's not a diff, return the content as is
        if "diff --git" not in diff_content and "@@" not in diff_content:
            return self._clean_raw_code(diff_content)

        original_lines = original_file.splitlines(keepends=True)
        diff_lines = diff_content.splitlines()

        result = []
        orig_index = 0

        for line in diff_lines:
            # Skip diff headers
            if line.startswith("diff --git") or line.startswith("---") or line.startswith("+++"):
                continue

            # Skip hunk headers
            if line.startswith("@@"):
                continue

            # Deletion
            if line.startswith("-"):
                orig_index += 1
                continue

            # Addition
            if line.startswith("+"):
                result.append(line[1:] + "\n")
                continue

            # Context line
            if orig_index < len(original_lines):
                result.append(original_lines[orig_index])
                orig_index += 1

        # Append remaining original content
        result.extend(original_lines[orig_index:])

        return "".join(result)