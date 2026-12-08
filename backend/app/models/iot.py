from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.agriculture import Plot
    from app.models.system import Alert


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plot_id: Mapped[int] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_uid: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    source_type: Mapped[str] = mapped_column(
        String(30), default="WOKWI", nullable=False, index=True
    )  # WOKWI | RASPBERRY_PI | ESP32
    firmware_version: Mapped[str] = mapped_column(String(40), default="v1.2.0", nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    mqtt_topic: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="ONLINE", nullable=False, index=True
    )  # ONLINE | OFFLINE | MAINTENANCE
    battery_level: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    signal_strength: Mapped[int] = mapped_column(Integer, default=-62, nullable=False)
    last_seen: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    plot: Mapped["Plot"] = relationship("Plot", back_populates="devices")
    sensors: Mapped[List["Sensor"]] = relationship(
        "Sensor", back_populates="device", cascade="all, delete-orphan"
    )
    readings: Mapped[List["SensorReading"]] = relationship(
        "SensorReading", back_populates="device", cascade="all, delete-orphan"
    )
    alerts: Mapped[List["Alert"]] = relationship(
        "Alert", back_populates="device", cascade="all, delete-orphan"
    )


class Sensor(Base):
    __tablename__ = "sensors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sensor_code: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    sensor_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # TEMPERATURE | HUMIDITY | SOIL_MOISTURE | WATER_LEVEL | PH | EC | LEAF_WETNESS
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    min_threshold: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_threshold: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    device: Mapped["Device"] = relationship("Device", back_populates="sensors")
    readings: Mapped[List["SensorReading"]] = relationship(
        "SensorReading", back_populates="sensor", cascade="all, delete-orphan"
    )


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sensor_id: Mapped[int] = mapped_column(
        ForeignKey("sensors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plot_id: Mapped[int] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_type: Mapped[str] = mapped_column(
        String(30), default="WOKWI", nullable=False, index=True
    )  # WOKWI | RASPBERRY_PI | ESP32 | MANUAL
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    quality_flag: Mapped[str] = mapped_column(
        String(30), default="VALID", nullable=False
    )  # VALID | OUT_OF_RANGE | ANOMALY
    raw_payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    sensor: Mapped["Sensor"] = relationship("Sensor", back_populates="readings")
    device: Mapped["Device"] = relationship("Device", back_populates="readings")
    plot: Mapped["Plot"] = relationship("Plot", back_populates="sensor_readings")
