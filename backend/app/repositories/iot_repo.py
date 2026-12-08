from typing import List, Optional, Tuple

from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.models.agriculture import Plot
from app.models.iot import Device, Sensor, SensorReading


class IoTRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_devices(
        self,
        farmer_id: Optional[int] = None,
        source_type: Optional[str] = None,
        status: Optional[str] = None,
        plot_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Device], int]:
        query = self.db.query(Device).options(
            joinedload(Device.plot),
            joinedload(Device.sensors),
        )
        if farmer_id is not None:
            query = query.join(Device.plot).filter(Plot.farmer_id == farmer_id)
        if source_type and source_type.upper() != "ALL":
            query = query.filter(Device.source_type == source_type.upper())
        if status:
            query = query.filter(Device.status == status.upper())
        if plot_id is not None:
            query = query.filter(Device.plot_id == plot_id)
        total = query.count()
        items = query.order_by(Device.id.asc()).offset(skip).limit(limit).all()
        return items, total

    def get_device(self, device_id: int, farmer_id: Optional[int] = None) -> Optional[Device]:
        query = (
            self.db.query(Device)
            .options(joinedload(Device.plot), joinedload(Device.sensors))
            .filter(Device.id == device_id)
        )
        if farmer_id is not None:
            query = query.join(Device.plot).filter(Plot.farmer_id == farmer_id)
        return query.first()

    def get_device_by_uid(self, device_uid: str) -> Optional[Device]:
        return (
            self.db.query(Device)
            .options(joinedload(Device.plot), joinedload(Device.sensors))
            .filter(Device.device_uid == device_uid)
            .first()
        )

    def get_latest_reading_for_sensor(self, sensor_id: int) -> Optional[SensorReading]:
        return (
            self.db.query(SensorReading)
            .filter(SensorReading.sensor_id == sensor_id)
            .order_by(desc(SensorReading.recorded_at), desc(SensorReading.id))
            .first()
        )

    def list_readings(
        self,
        farmer_id: Optional[int] = None,
        source_type: Optional[str] = None,
        plot_id: Optional[int] = None,
        device_id: Optional[int] = None,
        sensor_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 120,
    ) -> Tuple[List[SensorReading], int]:
        query = self.db.query(SensorReading).options(
            joinedload(SensorReading.sensor),
            joinedload(SensorReading.device),
            joinedload(SensorReading.plot),
        )
        if farmer_id is not None:
            query = query.join(SensorReading.plot).filter(Plot.farmer_id == farmer_id)
        if source_type and source_type.upper() != "ALL":
            query = query.filter(SensorReading.source_type == source_type.upper())
        if plot_id is not None:
            query = query.filter(SensorReading.plot_id == plot_id)
        if device_id is not None:
            query = query.filter(SensorReading.device_id == device_id)
        if sensor_type:
            query = query.join(SensorReading.sensor).filter(
                Sensor.sensor_type == sensor_type.upper()
            )
        total = query.count()
        items = (
            query.order_by(desc(SensorReading.recorded_at), desc(SensorReading.id))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total
