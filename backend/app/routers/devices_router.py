from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.iot import (
    DeviceCreate,
    DeviceResponse,
    DeviceUpdate,
    SensorResponse,
    SensorUpdate,
)
from app.services.iot_service import IoTService

router = APIRouter(prefix="/devices", tags=["Dispositivos IoT"])


@router.get("", response_model=PaginatedResponse[DeviceResponse])
def list_devices(
    source_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    plot_id: Optional[int] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = IoTService(db).list_devices(
        farmer_id=farmer.id if farmer else None,
        source_type=source_type,
        status=status_filter,
        plot_id=plot_id,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(
    payload: DeviceCreate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return IoTService(db).create_device(
        payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    payload: DeviceUpdate,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return IoTService(db).update_device(
        device_id, payload, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )


@router.put("/sensors/{sensor_id}", response_model=SensorResponse)
def update_sensor_thresholds(
    sensor_id: int,
    payload: SensorUpdate,
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return IoTService(db).update_sensor_thresholds(
        sensor_id, payload, scoped_farmer_id=farmer.id if farmer else None
    )


@router.delete("/{device_id}", response_model=MessageResponse)
def delete_device(
    device_id: int,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    IoTService(db).delete_device(
        device_id, scoped_farmer_id=farmer.id if farmer else None, actor_id=user.id
    )
    return MessageResponse(message="Dispositivo eliminado correctamente")
