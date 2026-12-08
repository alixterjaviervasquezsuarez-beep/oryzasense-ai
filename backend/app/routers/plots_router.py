from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.agriculture import PlotCreate, PlotResponse, PlotUpdate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services.agriculture_service import AgricultureService

router = APIRouter(prefix="/plots", tags=["Parcelas"])


@router.get("", response_model=PaginatedResponse[PlotResponse])
def list_plots(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = AgricultureService(db).list_plots(
        farmer_id=farmer.id if farmer else None,
        status=status_filter,
        search=search,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("", response_model=PlotResponse, status_code=status.HTTP_201_CREATED)
def create_plot(
    payload: PlotCreate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).create_plot(
        payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.put("/{plot_id}", response_model=PlotResponse)
def update_plot(
    plot_id: int,
    payload: PlotUpdate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return AgricultureService(db).update_plot(
        plot_id, payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.delete("/{plot_id}", response_model=MessageResponse)
def delete_plot(
    plot_id: int,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    AgricultureService(db).delete_plot(
        plot_id, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )
    return MessageResponse(message="Parcela eliminada correctamente")
