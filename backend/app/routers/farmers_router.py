from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_admin
from app.models.user import User
from app.schemas.agriculture import FarmerCreate, FarmerResponse, FarmerUpdate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services.agriculture_service import AgricultureService

router = APIRouter(prefix="/farmers", tags=["Agricultores"])


@router.get("", response_model=PaginatedResponse[FarmerResponse])
def list_farmers(
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    items, total = AgricultureService(db).list_farmers(search=search, skip=skip, limit=limit)
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("", response_model=FarmerResponse, status_code=status.HTTP_201_CREATED)
def create_farmer(
    payload: FarmerCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).create_farmer(payload, actor_id=admin.id)


@router.put("/{farmer_id}", response_model=FarmerResponse)
def update_farmer(
    farmer_id: int,
    payload: FarmerUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).update_farmer(farmer_id, payload, actor_id=admin.id)


@router.delete("/{farmer_id}", response_model=MessageResponse)
def delete_farmer(
    farmer_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    AgricultureService(db).delete_farmer(farmer_id, actor_id=admin.id)
    return MessageResponse(message="Agricultor eliminado correctamente")
