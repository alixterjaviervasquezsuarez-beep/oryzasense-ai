from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.iot import (
    SensorReadingResponse,
    TelemetryIngestRequest,
    TelemetrySimulateRequest,
)
from app.services.iot_service import IoTService

router = APIRouter(prefix="/telemetry", tags=["Telemetría IoT"])


@router.get("/readings", response_model=PaginatedResponse[SensorReadingResponse])
def list_readings(
    source_type: Optional[str] = Query(default=None),
    plot_id: Optional[int] = Query(default=None),
    device_id: Optional[int] = Query(default=None),
    sensor_type: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=300),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = IoTService(db).list_readings(
        farmer_id=farmer.id if farmer else None,
        source_type=source_type,
        plot_id=plot_id,
        device_id=device_id,
        sensor_type=sensor_type,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("/ingest")
async def ingest_telemetry(
    payload: TelemetryIngestRequest,
    db: Session = Depends(get_db),
):
    return await IoTService(db).ingest_rest_telemetry(payload)


@router.post("/simulate")
async def simulate_telemetry(
    payload: TelemetrySimulateRequest,
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return await IoTService(db).simulate_telemetry(
        payload, scoped_farmer_id=farmer.id if farmer else None
    )
