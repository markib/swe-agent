# src/swe_agent/services/patch_validator.py

import re
import ast
from typing import Tuple, Optional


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
    
    @staticmethod
    def contains_syntax_errors(patch_content: str) -> Tuple[bool, Optional[str]]:
        """
        Check if a patch contains syntax errors.
        
        Returns:
            Tuple of (has_error, error_message)
        """
        # Extract code from patch (removing diff markers)
        code = PatchValidator.extract_code_from_patch(patch_content)
        if not code:
            return False, None
        
        try:
            # Try to parse the code
            ast.parse(code)
            return False, None
        except SyntaxError as e:
            return True, f"Syntax error at line {e.lineno}: {e.msg}"
        except Exception as e:
            return True, str(e)

    @staticmethod
    def extract_code_from_patch(patch_content: str) -> str:
        """
        Extract the actual code from a unified diff patch.
        """
        lines = patch_content.split('\n')
        code_lines = []
        
        for line in lines:
            # Skip diff headers
            if line.startswith('diff --git') or line.startswith('---') or line.startswith('+++'):
                continue
            # Skip hunk headers
            if line.startswith('@@'):
                continue
            # Skip deletion lines
            if line.startswith('-'):
                continue
            # Keep addition lines (remove + prefix) and context lines
            if line.startswith('+'):
                code_lines.append(line[1:])
            elif line and not line.startswith('-'):
                code_lines.append(line)
        
        return '\n'.join(code_lines)

    @staticmethod
    def sanitize_patch(patch_content: str) -> str:
        """
        Sanitize patch content by removing markdown fences and extra whitespace.
        """
        if not patch_content:
            return ""
        
        # Remove markdown code fences
        patch_content = re.sub(r'```diff\n?', '', patch_content)
        patch_content = re.sub(r'```\n?', '', patch_content)
        
        # Remove trailing whitespace
        patch_content = '\n'.join(line.rstrip() for line in patch_content.splitlines())
        
        return patch_content.strip()

    @staticmethod
    def extract_target_file(patch_content: str) -> Optional[str]:
        """
        Extract the target file name from a unified diff patch.
        """
        if not patch_content:
            return None
        
        # Look for diff header
        diff_pattern = r'diff --git a/(.*?) b/(.*?)\n'
        match = re.search(diff_pattern, patch_content)
        if match:
            return match.group(2)  # Return the b/ (target) file
        
        # Look for --- header
        header_pattern = r'--- a/(.*?)\n'
        match = re.search(header_pattern, patch_content)
        if match:
            return match.group(1)
        
        # Look for +++ header
        header_pattern = r'\+\+\+ b/(.*?)\n'
        match = re.search(header_pattern, patch_content)
        if match:
            return match.group(1)
        
        return None

    @staticmethod
    def is_raw_code(patch_content: str) -> bool:
        """
        Check if the patch content is raw code (for new file creation).
        """
        if not patch_content:
            return False
        
        # If it doesn't have diff markers, it might be raw code
        if "diff --git" not in patch_content and "@@" not in patch_content:
            # Check if it looks like valid Python code
            try:
                ast.parse(patch_content)
                return True
            except:
                pass
        return False

    @staticmethod
    def validate_and_sanitize(patch: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate and sanitize a patch.
        
        Returns:
            Tuple of (is_valid, sanitized_patch, error_message)
        """
        if not patch:
            return False, "", "Empty patch"
        
        # Sanitize first
        sanitized = PatchValidator.sanitize_patch(patch)
        
        # Check if it's valid
        if PatchValidator.is_valid_patch(sanitized):
            return True, sanitized, None
        
        # Check if it's raw code
        if PatchValidator.is_raw_code(sanitized):
            # Convert raw code to a patch format
            # For now, just return it as is
            return True, sanitized, None
        
        # Check for syntax errors
        has_error, error_msg = PatchValidator.contains_syntax_errors(sanitized)
        if has_error:
            return False, sanitized, f"Syntax error: {error_msg}"
        
        return False, sanitized, "Invalid patch format"