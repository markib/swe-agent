# src/swe_agent/agents/coder.py

import re
from src.swe_agent.core.state import SWEState
from swe_agent.services.llm_factory import get_llm


def generate_patch(state: SWEState) -> str:
    """
    Generate a patch using the LLM.
    """
    # Check if we have context
    context = state.get('context', '')
    if not context:
        print("⚠️ No context provided to generate_patch")
        return ""
    
    # Check if this is a test file request
    issue = state.get("issue", "").lower()
    if "test" in issue and "generate_patch" in issue:
        # This is a test file - don't create it
        print("⚠️ Detected test file request - skipping")
        return ""
    
    coder_llm = get_llm(state["coder_provider"])

    # Build a more specific prompt
    system_prompt = """
You are a senior software engineer specializing in creating clean, production-ready Python code.

CRITICAL RULES:
1. ONLY create the implementation file requested by the user
2. Do NOT create test files unless explicitly asked
3. Do NOT create setup.py, requirements.txt, or other configuration files
4. Return ONLY the code for the requested file
5. Use proper Python syntax with 4-space indentation
6. Include docstrings for all classes and methods
7. Add type hints for all parameters and return values
8. Include proper error handling
"""

    user_prompt = f"""
ISSUE:
{state.get("issue", "")}

PLAN:
{state.get("plan", "")}

FILES:
{state.get("selected_files", [])}

CONTEXT:
{state.get("context", "")}

TASK TYPE: {"CREATE NEW FILE" if "create" in state.get("issue", "").lower() else "MODIFY EXISTING FILE"}

IMPORTANT: 
- If the task is "create calculator app", ONLY create calculator.py
- Do NOT create test files or configuration files
- Return the complete file content as raw Python code
"""

    response = coder_llm.chat(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )

    # Extract and clean the content
    if hasattr(response, "choices"):
        content = str(response.choices[0].message.content)
    else:
        content = str(response)

    # Clean the content
    return extract_and_clean_content(content, state.get("issue", ""))


def extract_and_clean_content(content: str, issue: str = "") -> str:
    """
    Extract and clean the content from LLM response.
    """
    if not content:
        return ""

    # Remove markdown code fences
    content = re.sub(r'```diff\n?', '', content)
    content = re.sub(r'```python\n?', '', content)
    content = re.sub(r'```\n?', '', content)
    
    # Remove explanatory text before the code
    lines = content.split('\n')
    code_lines = []
    in_code = False
    
    for line in lines:
        # Skip lines that are just explanations
        if line.strip().startswith('I\'ll') or line.strip().startswith('Since'):
            continue
        if line.strip().startswith('Here\'s') or line.strip().startswith('Let me'):
            continue
        if line.strip().startswith('The issue') or line.strip().startswith('This is'):
            continue
        
        # Keep code lines
        if line.strip() or line.strip().startswith('class') or line.strip().startswith('def'):
            code_lines.append(line)
            in_code = True
        elif in_code and line.strip():
            code_lines.append(line)
    
    # If we have code, join it
    if code_lines:
        code = '\n'.join(code_lines)
        return clean_raw_code(code)
    
    # Fallback: clean the entire content
    return clean_raw_code(content)


def clean_raw_code(content: str) -> str:
    """
    Clean raw Python code.
    """
    lines = content.split('\n')
    cleaned_lines = []
    in_multiline_docstring = False
    
    for line in lines:
        # Skip empty lines at the beginning
        if not cleaned_lines and not line.strip():
            continue
        
        # Handle multi-line docstrings
        if '"""' in line:
            in_multiline_docstring = not in_multiline_docstring
        
        # Keep the line
        cleaned_lines.append(line.rstrip())
    
    return '\n'.join(cleaned_lines)