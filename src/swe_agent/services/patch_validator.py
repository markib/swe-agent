import re


class PatchValidator:
    @staticmethod
    def is_valid_patch(patch: str) -> bool:
        """
        Basic validation for unified diff patches
        """

        if not patch or not isinstance(patch, str):
            return False

        # must be a git-style diff
        if "diff --git" not in patch:
            return False

        # must contain at least one hunk
        if "@@" not in patch:
            return False

        # must contain additions or deletions
        if "+" not in patch and "-" not in patch:
            return False

        # reject completely empty/whitespace-only patches
        if patch.strip() == "":
            return False

        # reject obviously broken patches
        if re.fullmatch(r"[\s\-\+@\.]*", patch):
            return False

        return True