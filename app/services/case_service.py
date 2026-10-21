"""
Case Management Service
Handles RED/AMBER case creation and tracking
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.db_models import Case, CaseStatus
from datetime import datetime
from typing import Optional


class CaseService:
    """Case creation and management"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_case(
        self,
        traveler_id: int,
        health_record_id: int,
        severity: int,
        title: str,
        description: Optional[str] = None
    ) -> Case:
        """
        Create a new case with auto-generated case number

        Args:
            traveler_id: Traveler ID
            health_record_id: Health record ID
            severity: 1-5
            title: Case title
            description: Case description

        Returns:
            Created Case object
        """
        # Generate case number: AHS-YYYY-NNNNN
        year = datetime.utcnow().year
        case_number = await self._generate_case_number(year)

        case = Case(
            case_number=case_number,
            traveler_id=traveler_id,
            health_record_id=health_record_id,
            status=CaseStatus.OPEN,
            severity=severity,
            title=title,
            description=description
        )

        self.db.add(case)
        await self.db.commit()
        await self.db.refresh(case)

        print(f"📋 Case created: {case_number} (Severity: {severity})")

        return case

    async def _generate_case_number(self, year: int) -> str:
        """
        Generate sequential case number for the year

        Format: AHS-YYYY-NNNNN (e.g., AHS-2026-00001)
        """
        # Get count of cases for this year
        result = await self.db.execute(
            select(func.count(Case.id))
            .where(Case.case_number.like(f"AHS-{year}-%"))
        )
        count = result.scalar() or 0

        # Next sequential number
        next_num = count + 1

        return f"AHS-{year}-{next_num:05d}"

    async def update_case_status(
        self,
        case_id: int,
        status: CaseStatus,
        resolution_notes: Optional[str] = None
    ) -> Case:
        """
        Update case status

        Args:
            case_id: Case ID
            status: New status
            resolution_notes: Optional resolution notes

        Returns:
            Updated Case object
        """
        result = await self.db.execute(
            select(Case).where(Case.id == case_id)
        )
        case = result.scalar_one_or_none()

        if not case:
            from fastapi import HTTPException, status as http_status
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=f"Case with ID {case_id} not found"
            )

        case.status = status

        if resolution_notes:
            case.resolution_notes = resolution_notes

        if status == CaseStatus.RESOLVED:
            case.resolved_at = datetime.utcnow()

        await self.db.commit()
        await self.db.refresh(case)

        return case
