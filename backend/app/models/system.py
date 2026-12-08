from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.agriculture import Plot
    from app.models.diagnosis import Diagnosis
    from app.models.iot import Device
    from app.models.user import User


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plot_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=True, index=True
    )
    device_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("devices.id", ondelete="SET NULL"), nullable=True
    )
    diagnosis_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("diagnoses.id", ondelete="SET NULL"), nullable=True
    )
    alert_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # SENSOR_THRESHOLD | DISEASE_DETECTED | PEST_DETECTED | DEVICE_OFFLINE | SYSTEM
    severity: Mapped[str] = mapped_column(
        String(30), default="WARNING", nullable=False, index=True
    )  # INFO | WARNING | HIGH | CRITICAL
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(
        String(40), default="SYSTEM", nullable=False, index=True
    )  # WOKWI | RASPBERRY_PI | AI_ENGINE | SYSTEM
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    resolved_by_user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    plot: Mapped[Optional["Plot"]] = relationship("Plot", back_populates="alerts")
    device: Mapped[Optional["Device"]] = relationship("Device", back_populates="alerts")
    diagnosis: Mapped[Optional["Diagnosis"]] = relationship("Diagnosis", back_populates="alerts")
    resolved_by: Mapped[Optional["User"]] = relationship("User")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    generated_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    report_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # INSPECTIONS_SUMMARY | TELEMETRY_AUDIT | PHYTOSANITARY_STATUS | PLOT_PERFORMANCE
    file_format: Mapped[str] = mapped_column(String(15), nullable=False)  # PDF | XLSX
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    download_url: Mapped[str] = mapped_column(String(500), nullable=False)
    filters_applied: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="READY", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    generated_by: Mapped["User"] = relationship("User", back_populates="reports")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    details: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    user: Mapped[Optional["User"]] = relationship("User", back_populates="activity_logs")
