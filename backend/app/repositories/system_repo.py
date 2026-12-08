from typing import List, Optional, Tuple

from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.models.agriculture import Plot
from app.models.system import ActivityLog, Alert, Report


class SystemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_alerts(
        self,
        farmer_id: Optional[int] = None,
        source_type: Optional[str] = None,
        severity: Optional[str] = None,
        is_resolved: Optional[bool] = None,
        is_read: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Alert], int]:
        query = self.db.query(Alert).options(
            joinedload(Alert.plot), joinedload(Alert.device)
        )
        if farmer_id is not None:
            query = query.join(Alert.plot).filter(Plot.farmer_id == farmer_id)
        if source_type and source_type.upper() != "ALL":
            query = query.filter(Alert.source_type == source_type.upper())
        if severity:
            query = query.filter(Alert.severity == severity.upper())
        if is_resolved is not None:
            query = query.filter(Alert.is_resolved == is_resolved)
        if is_read is not None:
            query = query.filter(Alert.is_read == is_read)
        total = query.count()
        items = (
            query.order_by(desc(Alert.created_at), desc(Alert.id))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def get_alert(self, alert_id: int, farmer_id: Optional[int] = None) -> Optional[Alert]:
        query = (
            self.db.query(Alert)
            .options(joinedload(Alert.plot), joinedload(Alert.device))
            .filter(Alert.id == alert_id)
        )
        if farmer_id is not None:
            query = query.join(Alert.plot).filter(Plot.farmer_id == farmer_id)
        return query.first()

    def list_reports(
        self, user_id: Optional[int] = None, skip: int = 0, limit: int = 50
    ) -> Tuple[List[Report], int]:
        query = self.db.query(Report).options(joinedload(Report.generated_by))
        if user_id is not None:
            query = query.filter(Report.generated_by_user_id == user_id)
        total = query.count()
        items = query.order_by(desc(Report.created_at)).offset(skip).limit(limit).all()
        return items, total

    def list_activity_logs(
        self, user_id: Optional[int] = None, skip: int = 0, limit: int = 80
    ) -> Tuple[List[ActivityLog], int]:
        query = self.db.query(ActivityLog).options(joinedload(ActivityLog.user))
        if user_id is not None:
            query = query.filter(ActivityLog.user_id == user_id)
        total = query.count()
        items = query.order_by(desc(ActivityLog.created_at)).offset(skip).limit(limit).all()
        return items, total

    def log_activity(
        self,
        user_id: Optional[int],
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        details: Optional[dict] = None,
        ip_address: Optional[str] = None,
    ) -> ActivityLog:
        entry = ActivityLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
            ip_address=ip_address,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry
