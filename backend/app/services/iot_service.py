import random
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.integrations.wokwi_adapter import NormalizedTelemetry, WokwiAdapter
from app.models.iot import Device, Sensor, SensorReading
from app.models.system import Alert
from app.repositories.agriculture_repo import AgricultureRepository
from app.repositories.iot_repo import IoTRepository
from app.repositories.system_repo import SystemRepository
from app.schemas.iot import (
    DeviceCreate,
    DeviceResponse,
    DeviceUpdate,
    SensorReadingResponse,
    SensorResponse,
    SensorUpdate,
    TelemetryIngestRequest,
    TelemetrySimulateRequest,
)
from app.services.ws_manager import ws_manager

DEFAULT_SENSORS = [
    ("TEMPERATURE", "°C", 18.0, 34.0),
    ("HUMIDITY", "%", 50.0, 88.0),
    ("SOIL_MOISTURE", "%", 55.0, 95.0),
    ("WATER_LEVEL", "cm", 3.0, 15.0),
    ("PH", "pH", 5.5, 7.2),
]


class IoTService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = IoTRepository(db)
        self.ag_repo = AgricultureRepository(db)
        self.system_repo = SystemRepository(db)

    def _serialize_device(self, device: Device) -> DeviceResponse:
        sensors_out: List[SensorResponse] = []
        for s in device.sensors:
            latest = self.repo.get_latest_reading_for_sensor(s.id)
            sensors_out.append(
                SensorResponse(
                    id=s.id,
                    device_id=s.device_id,
                    sensor_code=s.sensor_code,
                    sensor_type=s.sensor_type,
                    unit=s.unit,
                    min_threshold=s.min_threshold,
                    max_threshold=s.max_threshold,
                    is_active=s.is_active,
                    latest_value=latest.value if latest else None,
                    latest_recorded_at=latest.recorded_at if latest else None,
                )
            )

        return DeviceResponse(
            id=device.id,
            plot_id=device.plot_id,
            device_uid=device.device_uid,
            name=device.name,
            source_type=device.source_type,
            firmware_version=device.firmware_version,
            ip_address=device.ip_address,
            mqtt_topic=device.mqtt_topic,
            status=device.status,
            battery_level=device.battery_level,
            signal_strength=device.signal_strength,
            last_seen=device.last_seen,
            created_at=device.created_at,
            plot_code=device.plot.code if device.plot else None,
            plot_name=device.plot.name if device.plot else None,
            sensors=sensors_out,
        )

    @staticmethod
    def _serialize_reading(reading: SensorReading) -> SensorReadingResponse:
        return SensorReadingResponse(
            id=reading.id,
            sensor_id=reading.sensor_id,
            device_id=reading.device_id,
            plot_id=reading.plot_id,
            source_type=reading.source_type,
            value=reading.value,
            unit=reading.unit,
            quality_flag=reading.quality_flag,
            recorded_at=reading.recorded_at,
            sensor_type=reading.sensor.sensor_type if reading.sensor else None,
            device_uid=reading.device.device_uid if reading.device else None,
            plot_code=reading.plot.code if reading.plot else None,
            plot_name=reading.plot.name if reading.plot else None,
        )

    async def publish_ws_event(self, event_type: str, data: Dict[str, Any]) -> None:
        await ws_manager.broadcast(event_type, data)

    def list_devices(
        self,
        farmer_id: Optional[int],
        source_type: Optional[str],
        status: Optional[str],
        plot_id: Optional[int],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_devices(
            farmer_id=farmer_id,
            source_type=source_type,
            status=status,
            plot_id=plot_id,
            skip=skip,
            limit=limit,
        )
        return [self._serialize_device(d) for d in items], total

    def create_device(
        self, payload: DeviceCreate, scoped_farmer_id: Optional[int], actor_id: int
    ) -> DeviceResponse:
        plot = self.ag_repo.get_plot(payload.plot_id, farmer_id=scoped_farmer_id)
        if not plot:
            raise NotFoundException("Parcela", payload.plot_id)
        if self.repo.get_device_by_uid(payload.device_uid):
            raise ConflictException(f"Ya existe un dispositivo con UID {payload.device_uid}")

        topic = payload.mqtt_topic or f"oryzasense/telemetry/{payload.source_type.lower()}/{payload.device_uid}"
        device = Device(
            plot_id=payload.plot_id,
            device_uid=payload.device_uid,
            name=payload.name,
            source_type=payload.source_type.upper(),
            firmware_version=payload.firmware_version,
            ip_address=payload.ip_address or "10.42.0.120",
            mqtt_topic=topic,
            status="ONLINE",
            battery_level=100.0,
            signal_strength=-58,
            last_seen=datetime.now(timezone.utc),
        )
        self.db.add(device)
        self.db.flush()

        for stype, unit, smin, smax in DEFAULT_SENSORS:
            self.db.add(
                Sensor(
                    device_id=device.id,
                    sensor_code=f"{device.device_uid}-{stype[:4]}",
                    sensor_type=stype,
                    unit=unit,
                    min_threshold=smin,
                    max_threshold=smax,
                    is_active=True,
                )
            )
        self.db.commit()
        created = self.repo.get_device(device.id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_DEVICE",
            entity_type="DEVICE",
            entity_id=str(device.id),
            details={"device_uid": device.device_uid, "source_type": device.source_type},
        )
        return self._serialize_device(created)  # type: ignore[arg-type]

    def update_device(
        self,
        device_id: int,
        payload: DeviceUpdate,
        scoped_farmer_id: Optional[int],
        actor_id: int,
    ) -> DeviceResponse:
        device = self.repo.get_device(device_id, farmer_id=scoped_farmer_id)
        if not device:
            raise NotFoundException("Dispositivo", device_id)

        for field in ("plot_id", "name", "source_type", "firmware_version", "status", "battery_level"):
            val = getattr(payload, field)
            if val is not None:
                setattr(device, field, val)

        self.db.commit()
        updated = self.repo.get_device(device_id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_DEVICE",
            entity_type="DEVICE",
            entity_id=str(device_id),
        )
        return self._serialize_device(updated)  # type: ignore[arg-type]

    def update_sensor_thresholds(
        self, sensor_id: int, payload: SensorUpdate, scoped_farmer_id: Optional[int]
    ) -> SensorResponse:
        sensor = self.db.query(Sensor).filter(Sensor.id == sensor_id).first()
        if not sensor:
            raise NotFoundException("Sensor", sensor_id)
        device = self.repo.get_device(sensor.device_id, farmer_id=scoped_farmer_id)
        if not device:
            raise NotFoundException("Sensor", sensor_id)

        for field in ("min_threshold", "max_threshold", "is_active"):
            val = getattr(payload, field)
            if val is not None:
                setattr(sensor, field, val)
        self.db.commit()
        self.db.refresh(sensor)
        latest = self.repo.get_latest_reading_for_sensor(sensor.id)
        return SensorResponse(
            id=sensor.id,
            device_id=sensor.device_id,
            sensor_code=sensor.sensor_code,
            sensor_type=sensor.sensor_type,
            unit=sensor.unit,
            min_threshold=sensor.min_threshold,
            max_threshold=sensor.max_threshold,
            is_active=sensor.is_active,
            latest_value=latest.value if latest else None,
            latest_recorded_at=latest.recorded_at if latest else None,
        )

    def delete_device(
        self, device_id: int, scoped_farmer_id: Optional[int], actor_id: int
    ) -> None:
        device = self.repo.get_device(device_id, farmer_id=scoped_farmer_id)
        if not device:
            raise NotFoundException("Dispositivo", device_id)
        self.db.delete(device)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_DEVICE",
            entity_type="DEVICE",
            entity_id=str(device_id),
        )

    def list_readings(
        self,
        farmer_id: Optional[int],
        source_type: Optional[str],
        plot_id: Optional[int],
        device_id: Optional[int],
        sensor_type: Optional[str],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_readings(
            farmer_id=farmer_id,
            source_type=source_type,
            plot_id=plot_id,
            device_id=device_id,
            sensor_type=sensor_type,
            skip=skip,
            limit=limit,
        )
        return [self._serialize_reading(r) for r in items], total

    def ingest_normalized_telemetry(
        self, normalized: NormalizedTelemetry
    ) -> List[Tuple[str, Dict[str, Any]]]:
        device = self.repo.get_device_by_uid(normalized.device_uid)
        if not device:
            return []

        now = datetime.now(timezone.utc)
        device.status = "ONLINE"
        device.last_seen = now
        if normalized.battery_level is not None:
            device.battery_level = round(normalized.battery_level, 1)
        if normalized.signal_strength is not None:
            device.signal_strength = normalized.signal_strength

        sensor_map = {s.sensor_type: s for s in device.sensors if s.is_active}
        events: List[Tuple[str, Dict[str, Any]]] = []
        readings_payload: List[Dict[str, Any]] = []

        for stype, value in normalized.readings.items():
            sensor = sensor_map.get(stype)
            if not sensor:
                continue

            flag = "VALID"
            breached_msg = None
            if sensor.min_threshold is not None and value < sensor.min_threshold:
                flag = "OUT_OF_RANGE"
                breached_msg = f"valor {value} {sensor.unit} por debajo del mínimo ({sensor.min_threshold} {sensor.unit})"
            elif sensor.max_threshold is not None and value > sensor.max_threshold:
                flag = "OUT_OF_RANGE"
                breached_msg = f"valor {value} {sensor.unit} supera el máximo ({sensor.max_threshold} {sensor.unit})"

            reading = SensorReading(
                sensor_id=sensor.id,
                device_id=device.id,
                plot_id=device.plot_id,
                source_type=normalized.source_type or device.source_type,
                value=value,
                unit=sensor.unit,
                quality_flag=flag,
                raw_payload=normalized.raw_payload,
                recorded_at=now,
            )
            self.db.add(reading)
            self.db.flush()

            readings_payload.append(
                {
                    "id": reading.id,
                    "sensor_id": sensor.id,
                    "sensor_type": sensor.sensor_type,
                    "value": value,
                    "unit": sensor.unit,
                    "quality_flag": flag,
                    "device_id": device.id,
                    "device_uid": device.device_uid,
                    "plot_id": device.plot_id,
                    "plot_code": device.plot.code if device.plot else None,
                    "plot_name": device.plot.name if device.plot else None,
                    "source_type": reading.source_type,
                    "recorded_at": now.isoformat(),
                }
            )

            if breached_msg:
                severity = "CRITICAL" if stype in {"HUMIDITY", "WATER_LEVEL"} else "WARNING"
                alert = Alert(
                    plot_id=device.plot_id,
                    device_id=device.id,
                    alert_type="SENSOR_THRESHOLD",
                    severity=severity,
                    title=f"Umbral excedido en {stype} ({device.plot.code if device.plot else device.device_uid})",
                    message=f"El nodo {device.device_uid} ({reading.source_type}) registró {breached_msg}.",
                    source_type=reading.source_type,
                    is_read=False,
                    is_resolved=False,
                    created_at=now,
                )
                self.db.add(alert)
                self.db.flush()
                events.append(
                    (
                        "alert_created",
                        {
                            "id": alert.id,
                            "plot_id": alert.plot_id,
                            "plot_code": device.plot.code if device.plot else None,
                            "severity": alert.severity,
                            "title": alert.title,
                            "message": alert.message,
                            "source_type": alert.source_type,
                            "created_at": now.isoformat(),
                        },
                    )
                )

        self.db.commit()
        if readings_payload:
            events.insert(
                0,
                (
                    "telemetry_update",
                    {
                        "device_uid": device.device_uid,
                        "plot_id": device.plot_id,
                        "plot_code": device.plot.code if device.plot else None,
                        "source_type": normalized.source_type or device.source_type,
                        "readings": readings_payload,
                        "timestamp": now.isoformat(),
                    },
                ),
            )
        return events

    async def ingest_rest_telemetry(self, payload: TelemetryIngestRequest) -> Dict[str, Any]:
        normalized = WokwiAdapter.normalize_payload(
            {
                "device_uid": payload.device_uid,
                "source_type": payload.source_type,
                "readings": payload.readings,
                "battery_level": payload.battery_level,
                "signal_strength": payload.signal_strength,
            }
        )
        events = self.ingest_normalized_telemetry(normalized)
        if not events:
            raise NotFoundException("Dispositivo", payload.device_uid)
        for evt_type, evt_data in events:
            await self.publish_ws_event(evt_type, evt_data)
        return {"ingested": len(payload.readings), "events": len(events)}

    async def simulate_telemetry(
        self, payload: TelemetrySimulateRequest, scoped_farmer_id: Optional[int]
    ) -> Dict[str, Any]:
        if payload.device_id:
            device = self.repo.get_device(payload.device_id, farmer_id=scoped_farmer_id)
            if not device:
                raise NotFoundException("Dispositivo", payload.device_id)
            devices = [device]
        else:
            devices, _ = self.repo.list_devices(
                farmer_id=scoped_farmer_id,
                source_type=payload.source_type,
                limit=5,
            )
            if not devices:
                devices, _ = self.repo.list_devices(farmer_id=scoped_farmer_id, limit=5)

        if not devices:
            raise NotFoundException("Dispositivos IoT disponibles")

        target = random.choice(devices)
        if payload.anomaly_mode:
            metrics = {
                "TEMPERATURE": round(random.uniform(34.5, 37.2), 2),
                "HUMIDITY": round(random.uniform(89.5, 95.8), 2),
                "SOIL_MOISTURE": round(random.uniform(50.0, 62.0), 2),
                "WATER_LEVEL": round(random.uniform(1.8, 2.8), 2),
                "PH": round(random.uniform(7.3, 7.8), 2),
            }
        else:
            metrics = {
                "TEMPERATURE": round(random.uniform(24.5, 30.8), 2),
                "HUMIDITY": round(random.uniform(72.0, 84.5), 2),
                "SOIL_MOISTURE": round(random.uniform(70.0, 86.0), 2),
                "WATER_LEVEL": round(random.uniform(5.5, 10.5), 2),
                "PH": round(random.uniform(6.1, 6.8), 2),
            }

        normalized = WokwiAdapter.normalize_payload(
            {
                "device_uid": target.device_uid,
                "source_type": target.source_type,
                "readings": metrics,
                "battery_level": max(20.0, target.battery_level - random.uniform(0.0, 0.3)),
                "signal_strength": random.randint(-70, -45),
            }
        )
        events = self.ingest_normalized_telemetry(normalized)
        for evt_type, evt_data in events:
            await self.publish_ws_event(evt_type, evt_data)

        return {
            "device_uid": target.device_uid,
            "source_type": target.source_type,
            "plot_code": target.plot.code if target.plot else None,
            "readings": metrics,
            "anomaly_mode": payload.anomaly_mode,
        }
