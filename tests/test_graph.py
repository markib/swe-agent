# tests/test_graph.py
from unittest.mock import MagicMock, patch
from swe_agent.core.graph import app
from swe_agent.services.patch_service import PatchService


def test_graph_compiles_and_runs():
    # Don't mock apply_patch - let it run for real
    # But we need to ensure it doesn't actually modify files
    
    with patch("swe_agent.agents.planner.get_llm") as mock_planner_llm_factory, \
         patch("swe_agent.agents.coder.get_llm") as mock_coder_llm_factory, \
         patch("swe_agent.agents.reviewer.get_llm") as mock_reviewer_llm_factory, \
         patch("swe_agent.execution.execution_service.ExecutionService.run_tests") as mock_run_tests, \
         patch("swe_agent.services.repo_service.RepoService.list_files") as mock_list_files:

        mock_list_files.return_value = ["target_file.py"]

        # ---------------- Planner ----------------
        mock_planner = MagicMock()
        mock_planner.chat.return_value.choices[0].message.content = """
{
  "root_cause": "bug",
  "files_to_modify": ["target_file.py"],
  "fix_strategy": ["fix logic", "update return"]
}
"""
        mock_planner_llm_factory.return_value = mock_planner

        # ---------------- Coder ----------------
        mock_coder = MagicMock()
        mock_coder.chat.return_value.choices[0].message.content = "diff patch"
        mock_coder_llm_factory.return_value = mock_coder

        # ---------------- Reviewer ----------------
        mock_reviewer = MagicMock()
        mock_reviewer.chat.return_value.choices[0].message.content = "APPROVED"
        mock_reviewer_llm_factory.return_value = mock_reviewer

        mock_run_tests.return_value = (True, "ok")

        state = {
            "issue": "fix test",
            "subtasks": [],
            "repo_files": ["target_file.py"],
            "selected_files": ["target_file.py"],
            "plan": None,
            "failure_analysis": "",
            "patch": "",
            "iteration": 0,
            "max_iterations": 3,
            "failing_tests": "",
            "test_output": "",
            "tests_passed": False,
            "qdrant_results": [],
            "planner_provider": "nvdia",
            "coder_provider": "nvdia",
            "reviewer_provider": "ollama",
            "embedder_provider": "ollama",
        }

        result = app.invoke(state)

        result_dict = result.model_dump() if hasattr(result, "model_dump") else result

        assert result_dict["tests_passed"] is True
        assert result_dict["iteration"] >= 1
        
        # run_tests should be called at least once
        assert mock_run_tests.call_count >= 1