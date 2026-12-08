from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_farmer_or_admin
from app.models.user import User
from app.repositories.system_repo import SystemRepository
from app.schemas.common import PaginatedResponse
from app.schemas.system import ActivityLogResponse

router = APIRouter(prefix="/activity", tags=["Bitácora de Actividad"])


@router.get("", response_model=PaginatedResponse[ActivityLogResponse])
def list_activity_logs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    is_admin = user.role and user.role.name.upper() == "ADMIN"
    items, total = SystemRepository(db).list_activity_logs(
        user_id=None if is_admin else user.id, skip=skip, limit=limit
    )
    serialized = [
        ActivityLogResponse(
            id=item.id,
            user_id=item.user_id,
            user_name=item.user.full_name if item.user else "Sistema",
            action=item.action,
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            details=item.details,
            ip_address=item.ip_address,
            created_at=item.created_at,
        )
        for item in items
    ]
    return PaginatedResponse(items=serialized, total=total, skip=skip, limit=limit)
