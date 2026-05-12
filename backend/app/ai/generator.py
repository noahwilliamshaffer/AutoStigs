"""
LiteLLM generation pipeline. Generates AI draft narratives for STIG findings
and produces self-assessed confidence scores.
"""
from __future__ import annotations
from typing import Optional, List
import litellm
from .prompt_builder import build_draft_prompt, build_confidence_prompt, RagPassage
from ..core.config import settings


async def generate_draft(
    rule_id: str,
    rule_title: str,
    check_text: str,
    fix_text: str,
    severity: str,
    status: str,
    evidence_text: Optional[str] = None,
    rag_passages: Optional[List[RagPassage]] = None,
    model: Optional[str] = None,
) -> tuple[str, float]:
    """
    Generate a narrative draft and confidence score.
    Returns (narrative, confidence).
    """
    model = model or settings.litellm_model
    messages = build_draft_prompt(
        rule_id=rule_id,
        rule_title=rule_title,
        check_text=check_text,
        fix_text=fix_text,
        severity=severity,
        status=status,
        evidence_text=evidence_text,
        rag_passages=rag_passages,
    )

    response = await litellm.acompletion(
        model=model,
        messages=messages,
        max_tokens=512,
        temperature=0.2,
    )
    narrative = response.choices[0].message.content.strip()
    confidence = await _score_confidence(narrative, rule_title, evidence_text, model)
    return narrative, confidence


async def _score_confidence(
    narrative: str,
    rule_title: str,
    evidence_text: Optional[str],
    model: str,
) -> float:
    messages = build_confidence_prompt(narrative, rule_title, evidence_text)
    try:
        response = await litellm.acompletion(
            model=model,
            messages=messages,
            max_tokens=10,
            temperature=0.0,
        )
        raw = response.choices[0].message.content.strip()
        return max(0.0, min(1.0, float(raw)))
    except (ValueError, AttributeError):
        return 0.5
