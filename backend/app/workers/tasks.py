"""
Celery background tasks for AI draft generation.
Each finding is processed asynchronously so the API stays responsive.
"""
from __future__ import annotations
import asyncio
from .celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def generate_finding_draft(self, finding_id: str, model: str | None = None) -> dict:
    """Generate an AI narrative draft for a single finding and persist it."""
    try:
        return asyncio.run(_async_generate(finding_id, model))
    except Exception as exc:
        raise self.retry(exc=exc)


async def _async_generate(finding_id: str, model: str | None) -> dict:
    from ..db.session import AsyncSessionLocal
    from ..db.models.finding import Finding
    from ..rag.retriever import retrieve_similar
    from ..ai.generator import generate_draft
    from ..ai.prompt_builder import RagPassage
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Finding).where(Finding.id == finding_id))
        finding = result.scalar_one_or_none()
        if finding is None:
            return {"error": f"Finding {finding_id} not found"}

        rag_results = await retrieve_similar(
            f"{finding.title} {finding.check_text or ''}",
            top_k=5,
        )
        rag_passages = [
            RagPassage(
                rule_id=r["rule_id"],
                title=r["title"],
                check_text=r["check_text"],
                score=r["score"],
            )
            for r in rag_results
        ]

        narrative, confidence = await generate_draft(
            rule_id=finding.rule_id,
            rule_title=finding.title,
            check_text=finding.check_text or "",
            fix_text=finding.fix_text or "",
            severity=finding.severity.value,
            status=finding.status.value,
            rag_passages=rag_passages,
            model=model,
        )

        finding.ai_draft = narrative
        finding.ai_confidence = confidence
        await db.commit()

    return {"finding_id": finding_id, "confidence": confidence}


@celery_app.task
def generate_package_drafts(stig_package_id: str, model: str | None = None) -> dict:
    """Queue individual draft tasks for all not-reviewed findings in a package."""

    async def _get_ids() -> list[str]:
        from ..db.session import AsyncSessionLocal
        from ..db.models.finding import Finding, FindingStatus
        from sqlalchemy import select

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Finding.id).where(
                    Finding.stig_package_id == stig_package_id,
                    Finding.status == FindingStatus.not_reviewed,
                )
            )
            return [row[0] for row in result.fetchall()]

    finding_ids = asyncio.run(_get_ids())
    for fid in finding_ids:
        generate_finding_draft.delay(fid, model)
    return {"queued": len(finding_ids), "stig_package_id": stig_package_id}
