from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.system import AlertResponse
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alertas"])


@router.get("", response_model=PaginatedResponse[AlertResponse])
def list_alerts(
    source_type: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
    is_resolved: Optional[bool] = Query(default=None),
    is_read: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=80, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = AlertService(db).list_alerts(
        farmer_id=farmer.id if farmer else None,
        source_type=source_type,
        severity=severity,
        is_resolved=is_resolved,
        is_read=is_read,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.patch("/{alert_id}/read", response_model=AlertResponse)
def mark_alert_read(
    alert_id: int,
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AlertService(db).mark_read(alert_id, scoped_farmer_id=farmer.id if farmer else None)


@router.patch("/{alert_id}/resolve", response_model=AlertResponse)
def resolve_alert(
    alert_id: int,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AlertService(db).resolve_alert(
        alert_id, actor_id=user.id, scoped_farmer_id=farmer.id if farmer else None
    )
