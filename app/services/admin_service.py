"""
Admin Dashboard Service
Aggregated stats and case management
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.db_models import (
    User,
    HealthRecord,
    Alert,
    Case,
    CheckpointStatus,
    CaseStatus,
    UserRole
)
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class AdminService:
    """Admin dashboard and reporting"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_stats(self, days: int = 7) -> Dict:
        """
        Get dashboard statistics for last N days

        Args:
            days: Number of days to include

        Returns:
            Dict with aggregated metrics
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Total users by role
        result = await self.db.execute(
            select(User.role, func.count(User.id))
            .group_by(User.role)
        )
        users_by_role = dict(result.all())

        # Total screenings in period
        result = await self.db.execute(
            select(func.count(HealthRecord.id))
            .where(HealthRecord.created_at >= cutoff_date)
        )
        total_screenings = result.scalar() or 0

        # Screenings by status
        result = await self.db.execute(
            select(HealthRecord.checkpoint_status, func.count(HealthRecord.id))
            .where(HealthRecord.created_at >= cutoff_date)
            .group_by(HealthRecord.checkpoint_status)
        )
        screenings_by_status = {status.value: count for status, count in result.all()}

        # Active alerts
        result = await self.db.execute(
            select(func.count(Alert.id))
            .where(
                and_(
                    Alert.created_at >= cutoff_date,
                    Alert.acknowledged_at == None
                )
            )
        )
        active_alerts = result.scalar() or 0

        # Open cases
        result = await self.db.execute(
            select(func.count(Case.id))
            .where(Case.status.in_([CaseStatus.OPEN, CaseStatus.UNDER_INVESTIGATION]))
        )
        open_cases = result.scalar() or 0

        # RED cases (critical)
        result = await self.db.execute(
            select(func.count(Case.id))
            .where(
                and_(
                    Case.severity == 5,
                    Case.status != CaseStatus.RESOLVED
                )
            )
        )
        critical_cases = result.scalar() or 0

        # Average risk score
        result = await self.db.execute(
            select(func.avg(HealthRecord.ml_risk_score))
            .where(
                and_(
                    HealthRecord.created_at >= cutoff_date,
                    HealthRecord.ml_risk_score != None
                )
            )
        )
        avg_risk_score = result.scalar() or 0.0

        return {
            "period_days": days,
            "users": {
                "total": sum(users_by_role.values()),
                "by_role": {role.value: count for role, count in users_by_role.items()}
            },
            "screenings": {
                "total": total_screenings,
                "by_status": screenings_by_status,
                "avg_risk_score": round(float(avg_risk_score), 3)
            },
            "alerts": {
                "active": active_alerts
            },
            "cases": {
                "open": open_cases,
                "critical": critical_cases
            },
            "generated_at": datetime.utcnow().isoformat()
        }

    async def list_cases(
        self,
        status_filter: Optional[CaseStatus] = None,
        severity_min: Optional[int] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        List cases with optional filters

        Args:
            status_filter: Filter by case status
            severity_min: Minimum severity (1-5)
            limit: Max number of cases

        Returns:
            List of case dicts
        """
        query = select(Case, User).join(User, Case.traveler_id == User.id)

        # Apply filters
        if status_filter:
            query = query.where(Case.status == status_filter)

        if severity_min:
            query = query.where(Case.severity >= severity_min)

        # Order by most recent first
        query = query.order_by(Case.created_at.desc()).limit(limit)

        result = await self.db.execute(query)
        cases = result.all()

        case_list = []
        for case, traveler in cases:
            case_list.append({
                "case_id": case.id,
                "case_number": case.case_number,
                "status": case.status.value,
                "severity": case.severity,
                "title": case.title,
                "traveler": {
                    "id": traveler.id,
                    "full_name": traveler.full_name,
                    "phone": traveler.phone
                },
                "created_at": case.created_at.isoformat(),
                "resolved_at": case.resolved_at.isoformat() if case.resolved_at else None
            })

        return case_list
