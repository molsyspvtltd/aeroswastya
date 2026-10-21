"""
Admin Dashboard API Routes
Statistics, case management, and system overview
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.services.admin_service import AdminService
from app.services.case_service import CaseService
from app.dependencies import require_admin
from app.models.db_models import CaseStatus, User
from pydantic import BaseModel


router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


class UpdateCaseStatusRequest(BaseModel):
    """Update case status"""
    status: CaseStatus
    resolution_notes: Optional[str] = None


@router.get("/dashboard")
async def get_dashboard(
    days: int = Query(7, ge=1, le=90, description="Number of days for statistics"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin)
):
    """
    Get dashboard statistics

    **Requires**: ADMIN role

    Returns aggregated metrics:
    - User counts by role
    - Screening stats by status
    - Active alerts
    - Open cases
    - Average risk score
    """
    admin_service = AdminService(db)
    return await admin_service.get_dashboard_stats(days)


@router.get("/cases")
async def list_cases(
    status: Optional[CaseStatus] = Query(None, description="Filter by status"),
    severity_min: Optional[int] = Query(None, ge=1, le=5, description="Minimum severity"),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin)
):
    """
    List cases with optional filters

    **Requires**: ADMIN role

    Returns list of cases with traveler details.
    """
    admin_service = AdminService(db)
    cases = await admin_service.list_cases(status, severity_min, limit)

    return {
        "count": len(cases),
        "cases": cases
    }


@router.patch("/case/{case_id}/status")
async def update_case_status(
    case_id: int,
    request: UpdateCaseStatusRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin)
):
    """
    Update case status

    **Requires**: ADMIN role

    Allows marking cases as RESOLVED, ESCALATED_TO_ICMR, etc.
    """
    case_service = CaseService(db)
    updated_case = await case_service.update_case_status(
        case_id,
        request.status,
        request.resolution_notes
    )

    return {
        "message": "Case status updated",
        "case_id": updated_case.id,
        "case_number": updated_case.case_number,
        "status": updated_case.status.value,
        "resolved_at": updated_case.resolved_at.isoformat() if updated_case.resolved_at else None
    }
