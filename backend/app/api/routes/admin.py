from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from ..deps import require_role, get_db
from ...db.models.user import User, UserRole
from ...db.models.finding import Finding

router = APIRouter()


class SystemStats(BaseModel):
    total_users: int
    total_findings: int
    ai_drafted: int


@router.get("/stats", response_model=SystemStats)
async def get_stats(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role(UserRole.admin)),
):
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar()
    total_findings = (await db.execute(select(func.count()).select_from(Finding))).scalar()
    ai_drafted = (
        await db.execute(
            select(func.count()).select_from(Finding).where(Finding.ai_draft.isnot(None))
        )
    ).scalar()
    return SystemStats(total_users=total_users, total_findings=total_findings, ai_drafted=ai_drafted)
