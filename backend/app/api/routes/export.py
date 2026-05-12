from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..deps import get_current_user, get_db
from ...db.models.user import User
from ...db.models.stig import StigPackage
from ...db.models.finding import Finding
from ...export.ckl_export import generate_ckl

router = APIRouter()


@router.get("/{stig_package_id}/ckl")
async def export_ckl(
    stig_package_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(StigPackage).where(StigPackage.id == stig_package_id))
    pkg = result.scalar_one_or_none()
    if not pkg:
        raise HTTPException(status_code=404, detail="STIG package not found")

    findings_result = await db.execute(select(Finding).where(Finding.stig_package_id == stig_package_id))
    findings = findings_result.scalars().all()

    ckl_bytes = generate_ckl(pkg, findings)
    return Response(
        content=ckl_bytes,
        media_type="application/xml",
        headers={"Content-Disposition": f'attachment; filename="{pkg.benchmark_id}.ckl"'},
    )
