import os
import uuid
import aiofiles
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel
from ..deps import get_current_user, get_db
from ...db.models.user import User
from ...db.models.evidence import Evidence
from ...core.config import settings

router = APIRouter()


class EvidenceOut(BaseModel):
    id: str
    finding_id: str
    filename: str
    content_type: str
    file_size: int

    class Config:
        from_attributes = True


@router.post("/{finding_id}/upload", response_model=EvidenceOut, status_code=status.HTTP_201_CREATED)
async def upload_evidence(
    finding_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    os.makedirs(settings.upload_dir, exist_ok=True)
    dest = os.path.join(settings.upload_dir, f"{uuid.uuid4()}_{file.filename}")
    content = await file.read()
    async with aiofiles.open(dest, "wb") as f:
        await f.write(content)

    ev = Evidence(
        finding_id=finding_id,
        uploaded_by=current_user.id,
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        file_path=dest,
        file_size=len(content),
    )
    db.add(ev)
    await db.commit()
    await db.refresh(ev)
    return ev


@router.get("/{finding_id}", response_model=List[EvidenceOut])
async def list_evidence(
    finding_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Evidence).where(Evidence.finding_id == finding_id))
    return result.scalars().all()
