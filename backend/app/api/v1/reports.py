"""CLEARPATH CDP — Executive Reports Router."""
from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.dependencies import DbSession, RequireOperator
from app.models.declaration import CustomsDeclaration

router = APIRouter()

@router.get("/dashboard")
async def get_executive_dashboard(
    operator: RequireOperator,
    db: DbSession,
):
    """Get aggregated metrics for the executive dashboard."""
    # Total declarations by status
    stmt = select(CustomsDeclaration.status, func.count(CustomsDeclaration.id)).group_by(CustomsDeclaration.status)
    result = await db.execute(stmt)
    status_counts = dict(result.all())
    
    # Jalur distribution
    stmt_jalur = select(CustomsDeclaration.kode_jalur, func.count(CustomsDeclaration.id)).filter(
        CustomsDeclaration.kode_jalur.isnot(None)
    ).group_by(CustomsDeclaration.kode_jalur)
    result_jalur = await db.execute(stmt_jalur)
    jalur_counts = dict(result_jalur.all())
    
    # Map to readable names
    jalur_map = {"H": "Hijau", "K": "Kuning", "M": "Merah"}
    jalur_readable = {jalur_map.get(k, k): v for k, v in jalur_counts.items()}
    
    return {
        "timestamp": datetime.now(),
        "total_declarations": sum(status_counts.values()),
        "by_status": status_counts,
        "by_jalur": jalur_readable,
    }
