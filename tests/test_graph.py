from unittest.mock import MagicMock, patch
from swe_agent.graph import app


def test_graph_compiles_and_runs():
    # Mock llm factory get_llm
    with patch("swe_agent.agents.planner.get_llm") as mock_planner_llm_factory, \
         patch("swe_agent.agents.coder.get_llm") as mock_coder_llm_factory, \
         patch("swe_agent.agents.reviewer.get_llm") as mock_reviewer_llm_factory, \
         patch("swe_agent.services.execution_service.ExecutionService.run_tests") as mock_run_tests:

        # Mock the LLM client behavior
        mock_planner = MagicMock()
        mock_planner.chat.return_value = MagicMock()
        mock_planner.chat.return_value.choices = [MagicMock()]
        mock_planner.chat.return_value.choices[0].message.content = "ROOT_CAUSE:\nfix\nFILES_TO_MODIFY:\n- target_file.py\nFIX_STRATEGY:\n1. fix it"
        mock_planner_llm_factory.return_value = mock_planner

        mock_coder = MagicMock()
        mock_coder.chat.return_value = MagicMock()
        mock_coder.chat.return_value.choices = [MagicMock()]
        mock_coder.chat.return_value.choices[0].message.content = "diff --git a/target_file.py b/target_file.py\nindex 123456..789101 100\n--- a/target_file.py\n+++ b/target_file.py\n@@ -1 +1 @@\n-old\n+new"
        mock_coder_llm_factory.return_value = mock_coder

        mock_reviewer = MagicMock()
        mock_reviewer.chat.return_value = MagicMock()
        mock_reviewer.chat.return_value.choices = [MagicMock()]
        mock_reviewer.chat.return_value.choices[0].message.content = "APPROVED"
        mock_reviewer_llm_factory.return_value = mock_reviewer

        # Mock test runner
        mock_run_tests.return_value = (True, "all passed")

        # Mock patcher
        with patch("swe_agent.graph.patcher.apply_patch") as mock_apply_patch, \
             patch("swe_agent.graph.repo.list_files") as mock_list_files, \
             patch("swe_agent.graph.repo.read_file") as mock_read_file:

            mock_list_files.return_value = ["target_file.py"]
            mock_read_file.return_value = "old"
            mock_apply_patch.return_value = True

            state = {
                "issue": "fix test",
                "failing_tests": "",
                "plan": "",
                "context": "",
                "patch": "",
                "test_output": "",
                "tests_passed": False,
                "iteration": 0,
                "max_iterations": 3,
                "planner_provider": "gemini",
                "coder_provider": "ollama",
                "reviewer_provider": "ollama",
            }

            result = app.invoke(state)

            assert result["tests_passed"] is True
            assert result["iteration"] == 1
            mock_apply_patch.assert_called_once_with("target_file.py", mock_coder.chat.return_value.choices[0].message.content)
