from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.system import Alert
from app.repositories.system_repo import SystemRepository
from app.schemas.system import AlertResponse


class AlertService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = SystemRepository(db)

    @staticmethod
    def serialize_alert(alert: Alert) -> AlertResponse:
        return AlertResponse(
            id=alert.id,
            plot_id=alert.plot_id,
            device_id=alert.device_id,
            diagnosis_id=alert.diagnosis_id,
            alert_type=alert.alert_type,
            severity=alert.severity,
            title=alert.title,
            message=alert.message,
            source_type=alert.source_type,
            is_read=alert.is_read,
            is_resolved=alert.is_resolved,
            resolved_by_user_id=alert.resolved_by_user_id,
            resolved_at=alert.resolved_at,
            created_at=alert.created_at,
            plot_code=alert.plot.code if alert.plot else None,
            plot_name=alert.plot.name if alert.plot else None,
            device_uid=alert.device.device_uid if alert.device else None,
        )

    def list_alerts(
        self,
        farmer_id: Optional[int],
        source_type: Optional[str],
        severity: Optional[str],
        is_resolved: Optional[bool],
        is_read: Optional[bool],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_alerts(
            farmer_id=farmer_id,
            source_type=source_type,
            severity=severity,
            is_resolved=is_resolved,
            is_read=is_read,
            skip=skip,
            limit=limit,
        )
        return [self.serialize_alert(a) for a in items], total

    def mark_read(self, alert_id: int, scoped_farmer_id: Optional[int]) -> AlertResponse:
        alert = self.repo.get_alert(alert_id, farmer_id=scoped_farmer_id)
        if not alert:
            raise NotFoundException("Alerta", alert_id)
        alert.is_read = True
        self.db.commit()
        self.db.refresh(alert)
        return self.serialize_alert(alert)

    def resolve_alert(
        self, alert_id: int, actor_id: int, scoped_farmer_id: Optional[int]
    ) -> AlertResponse:
        alert = self.repo.get_alert(alert_id, farmer_id=scoped_farmer_id)
        if not alert:
            raise NotFoundException("Alerta", alert_id)
        alert.is_read = True
        alert.is_resolved = True
        alert.resolved_by_user_id = actor_id
        alert.resolved_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(alert)
        self.repo.log_activity(
            user_id=actor_id,
            action="RESOLVE_ALERT",
            entity_type="ALERT",
            entity_id=str(alert.id),
            details={"title": alert.title},
        )
        return self.serialize_alert(alert)
