"""
Tests for the AI prompt builder module.
Verifies that prompts are structured correctly for LiteLLM consumption.
"""
import pytest
from app.ai.prompt_builder import build_draft_prompt, build_confidence_prompt, RagPassage, SYSTEM_PROMPT


class TestBuildDraftPrompt:
    def test_returns_message_list(self):
        messages = build_draft_prompt(
            rule_id="SV-254254r958364_rule",
            rule_title="Test Rule",
            check_text="Verify the setting.",
            fix_text="Apply the fix.",
            severity="high",
            status="open",
        )
        assert isinstance(messages, list)
        assert len(messages) == 2

    def test_system_role_first(self):
        messages = build_draft_prompt("R1", "T", "C", "F", "high", "open")
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == SYSTEM_PROMPT

    def test_user_role_second(self):
        messages = build_draft_prompt("R1", "T", "C", "F", "high", "open")
        assert messages[1]["role"] == "user"

    def test_rule_id_in_user_message(self):
        messages = build_draft_prompt("SV-99999_rule", "Test", "Check", "Fix", "medium", "open")
        assert "SV-99999_rule" in messages[1]["content"]

    def test_rag_passages_included(self):
        passages = [RagPassage(rule_id="SV-111", title="Old Rule", check_text="Old check", score=0.92)]
        messages = build_draft_prompt("R1", "T", "C", "F", "high", "open", rag_passages=passages)
        assert "SV-111" in messages[1]["content"]

    def test_evidence_text_included(self):
        messages = build_draft_prompt("R1", "T", "C", "F", "low", "open", evidence_text="Registry value: 0")
        assert "Registry value: 0" in messages[1]["content"]

    def test_evidence_truncated_at_2000_chars(self):
        long_evidence = "A" * 3000
        messages = build_draft_prompt("R1", "T", "C", "F", "low", "open", evidence_text=long_evidence)
        user_content = messages[1]["content"]
        assert "A" * 2000 in user_content
        assert "A" * 2001 not in user_content


class TestBuildConfidencePrompt:
    def test_returns_message_list(self):
        messages = build_confidence_prompt("The system was configured.", "Test Rule")
        assert isinstance(messages, list)
        assert len(messages) == 2

    def test_narrative_in_user_message(self):
        messages = build_confidence_prompt("My narrative text.", "My Rule")
        assert "My narrative text." in messages[1]["content"]
