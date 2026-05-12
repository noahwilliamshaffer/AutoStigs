from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel
from ..deps import get_current_user, get_db
from ...db.models.user import User
from ...db.models.stig import StigPackage

router = APIRouter()


class StigPackageOut(BaseModel):
    id: str
    title: str
    version: str
    release: str
    benchmark_id: str
    stig_type: str

    class Config:
        from_attributes = True


@router.get("/", response_model=List[StigPackageOut])
async def list_stigs(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(StigPackage))
    return result.scalars().all()


@router.post("/upload-ckl", status_code=status.HTTP_202_ACCEPTED)
async def upload_ckl(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    # Parsed and persisted in Week 3
    return {"filename": file.filename, "status": "queued", "size": len(content)}


@router.post("/upload-xccdf", status_code=status.HTTP_202_ACCEPTED)
async def upload_xccdf(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    return {"filename": file.filename, "status": "queued", "size": len(content)}


@router.post("/upload-nessus", status_code=status.HTTP_202_ACCEPTED)
async def upload_nessus(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    return {"filename": file.filename, "status": "queued", "size": len(content)}
