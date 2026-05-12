from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
from ..deps import get_current_user, get_db
from ...db.models.user import User
from ...db.models.finding import Finding, FindingStatus

router = APIRouter()


class FindingOut(BaseModel):
    id: str
    rule_id: str
    vuln_id: str
    title: str
    severity: str
    status: str
    ai_draft: Optional[str] = None
    ai_confidence: Optional[float] = None

    class Config:
        from_attributes = True


class FindingUpdate(BaseModel):
    status: Optional[FindingStatus] = None
    reviewer_notes: Optional[str] = None


@router.get("/", response_model=List[FindingOut])
async def list_findings(
    stig_package_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Finding)
    if stig_package_id:
        query = query.where(Finding.stig_package_id == stig_package_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{finding_id}", response_model=FindingOut)
async def get_finding(
    finding_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Finding).where(Finding.id == finding_id))
    finding = result.scalar_one_or_none()
    if not finding:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Finding not found")
    return finding


@router.patch("/{finding_id}", response_model=FindingOut)
async def update_finding(
    finding_id: str,
    payload: FindingUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Finding).where(Finding.id == finding_id))
    finding = result.scalar_one_or_none()
    if not finding:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Finding not found")
    if payload.status is not None:
        finding.status = payload.status
    if payload.reviewer_notes is not None:
        finding.reviewer_notes = payload.reviewer_notes
    await db.commit()
    await db.refresh(finding)
    return finding
