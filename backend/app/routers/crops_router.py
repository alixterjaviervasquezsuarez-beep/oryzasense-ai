from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.agriculture import CropCreate, CropResponse, CropUpdate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services.agriculture_service import AgricultureService

router = APIRouter(prefix="/crops", tags=["Cultivos"])


@router.get("", response_model=PaginatedResponse[CropResponse])
def list_crops(
    plot_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = AgricultureService(db).list_crops(
        farmer_id=farmer.id if farmer else None,
        plot_id=plot_id,
        status=status_filter,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("", response_model=CropResponse, status_code=status.HTTP_201_CREATED)
def create_crop(
    payload: CropCreate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).create_crop(
        payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.put("/{crop_id}", response_model=CropResponse)
def update_crop(
    crop_id: int,
    payload: CropUpdate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).update_crop(
        crop_id, payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.delete("/{crop_id}", response_model=MessageResponse)
def delete_crop(
    crop_id: int,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    AgricultureService(db).delete_crop(
        crop_id, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )
    return MessageResponse(message="Cultivo eliminado correctamente")
