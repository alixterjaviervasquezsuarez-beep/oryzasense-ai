from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase


class SensorResponse(ORMBase):
    id: int
    device_id: int
    sensor_code: str
    sensor_type: str
    unit: str
    min_threshold: Optional[float] = None
    max_threshold: Optional[float] = None
    is_active: bool
    latest_value: Optional[float] = None
    latest_recorded_at: Optional[datetime] = None


class SensorUpdate(BaseModel):
    min_threshold: Optional[float] = None
    max_threshold: Optional[float] = None
    is_active: Optional[bool] = None


class DeviceCreate(BaseModel):
    plot_id: int
    device_uid: str = Field(min_length=3, max_length=80)
    name: str = Field(min_length=2, max_length=150)
    source_type: str = Field(default="WOKWI", pattern="^(WOKWI|RASPBERRY_PI|ESP32)$")
    firmware_version: str = "v2.1.0"
    ip_address: Optional[str] = None
    mqtt_topic: Optional[str] = None


class DeviceUpdate(BaseModel):
    plot_id: Optional[int] = None
    name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    source_type: Optional[str] = Field(default=None, pattern="^(WOKWI|RASPBERRY_PI|ESP32)$")
    firmware_version: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(ONLINE|OFFLINE|MAINTENANCE)$")
    battery_level: Optional[float] = Field(default=None, ge=0, le=100)


class DeviceResponse(ORMBase):
    id: int
    plot_id: int
    device_uid: str
    name: str
    source_type: str
    firmware_version: str
    ip_address: Optional[str] = None
    mqtt_topic: str
    status: str
    battery_level: float
    signal_strength: int
    last_seen: Optional[datetime] = None
    created_at: datetime
    plot_code: Optional[str] = None
    plot_name: Optional[str] = None
    sensors: List[SensorResponse] = []


class SensorReadingResponse(ORMBase):
    id: int
    sensor_id: int
    device_id: int
    plot_id: int
    source_type: str
    value: float
    unit: str
    quality_flag: str
    recorded_at: datetime
    sensor_type: Optional[str] = None
    device_uid: Optional[str] = None
    plot_code: Optional[str] = None
    plot_name: Optional[str] = None


class TelemetryIngestRequest(BaseModel):
    device_uid: str
    source_type: Optional[str] = None
    readings: Dict[str, float]
    battery_level: Optional[float] = None
    signal_strength: Optional[int] = None
    raw_payload: Optional[Dict[str, Any]] = None


class TelemetrySimulateRequest(BaseModel):
    device_id: Optional[int] = None
    source_type: str = Field(default="WOKWI", pattern="^(WOKWI|RASPBERRY_PI|ESP32)$")
    anomaly_mode: bool = False
