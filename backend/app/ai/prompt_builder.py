"""
Builds structured prompts for STIG finding narrative generation.
Prompt includes the STIG rule context, retrieved RAG passages,
and any system-specific evidence text.
"""
from __future__ import annotations
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class RagPassage:
    rule_id: str
    title: str
    check_text: str
    score: float


SYSTEM_PROMPT = """You are an expert cybersecurity analyst specializing in DISA STIG compliance documentation.
Your task is to write a professional, concise compliance narrative for a STIG finding.

Guidelines:
- Write in third person, past tense ("The system was configured...", "The reviewer verified...")
- Be factual and specific — reference actual configuration evidence when provided
- Do not speculate. If evidence is ambiguous, say so.
- Output only the narrative text, no headers or bullet points
- Target length: 3–6 sentences"""


def build_draft_prompt(
    rule_id: str,
    rule_title: str,
    check_text: str,
    fix_text: str,
    severity: str,
    status: str,
    evidence_text: Optional[str] = None,
    rag_passages: Optional[List[RagPassage]] = None,
) -> List[dict]:
    """Build the messages list for a LiteLLM chat completion call."""
    user_parts = [
        "## STIG Finding",
        f"**Rule ID:** {rule_id}",
        f"**Title:** {rule_title}",
        f"**Severity:** {severity.upper()}",
        f"**Status:** {status}",
        "",
        "### Check Procedure",
        check_text or "(no check text provided)",
        "",
        "### Fix Action",
        fix_text or "(no fix text provided)",
    ]

    if rag_passages:
        user_parts += ["", "### Similar Findings (RAG Context)"]
        for p in rag_passages[:3]:
            user_parts.append(f"- **{p.rule_id}** (similarity: {p.score:.2f}): {p.check_text[:300]}")

    if evidence_text:
        user_parts += [
            "",
            "### System Evidence",
            evidence_text[:2000],
        ]

    user_parts.append("\nWrite the compliance narrative for this finding.")

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "\n".join(user_parts)},
    ]


def build_confidence_prompt(
    narrative: str,
    rule_title: str,
    evidence_text: Optional[str] = None,
) -> List[dict]:
    """Build a prompt that asks the model to self-rate confidence in the narrative."""
    user_content = (
        f'Rate your confidence (0.0–1.0) in the following compliance narrative for: "{rule_title}"\n\n'
        f"Narrative:\n{narrative}\n\n"
        f'{"Evidence provided: yes" if evidence_text else "Evidence provided: none"}\n\n'
        "Respond with ONLY a float between 0.0 and 1.0 (e.g., 0.85). No explanation."
    )
    return [
        {"role": "system", "content": "You are a quality reviewer for cybersecurity compliance documentation."},
        {"role": "user", "content": user_content},
    ]
