from typing import List, Optional, Tuple

from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.models.agriculture import Plot
from app.models.diagnosis import Inspection


class DiagnosisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_inspections(
        self,
        farmer_id: Optional[int] = None,
        plot_id: Optional[int] = None,
        category: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> Tuple[List[Inspection], int]:
        query = self.db.query(Inspection).options(
            joinedload(Inspection.plot),
            joinedload(Inspection.crop),
            joinedload(Inspection.requested_by),
            joinedload(Inspection.images),
            joinedload(Inspection.diagnoses),
        )
        if farmer_id is not None:
            query = query.join(Inspection.plot).filter(Plot.farmer_id == farmer_id)
        if plot_id is not None:
            query = query.filter(Inspection.plot_id == plot_id)
        if category:
            query = query.join(Inspection.diagnoses).filter(
                Inspection.diagnoses.any(category=category.upper())
            )
        total = query.count()
        items = (
            query.order_by(desc(Inspection.inspected_at), desc(Inspection.id))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def get_inspection(
        self, inspection_id: int, farmer_id: Optional[int] = None
    ) -> Optional[Inspection]:
        query = (
            self.db.query(Inspection)
            .options(
                joinedload(Inspection.plot),
                joinedload(Inspection.crop),
                joinedload(Inspection.requested_by),
                joinedload(Inspection.images),
                joinedload(Inspection.diagnoses),
            )
            .filter(Inspection.id == inspection_id)
        )
        if farmer_id is not None:
            query = query.join(Inspection.plot).filter(Plot.farmer_id == farmer_id)
        return query.first()
