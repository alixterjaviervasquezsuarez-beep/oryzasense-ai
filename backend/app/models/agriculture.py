from datetime import date, datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.diagnosis import Inspection
    from app.models.iot import Device, SensorReading
    from app.models.system import Alert
    from app.models.user import User


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Farmer(Base):
    __tablename__ = "farmers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    document_id: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    farm_name: Mapped[str] = mapped_column(String(180), nullable=False)
    region: Mapped[str] = mapped_column(String(100), nullable=False)
    province: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    district: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    experience_years: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship("User", back_populates="farmer_profile")
    plots: Mapped[List["Plot"]] = relationship(
        "Plot", back_populates="farmer", cascade="all, delete-orphan"
    )


class Plot(Base):
    __tablename__ = "plots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farmer_id: Mapped[int] = mapped_column(
        ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    area_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    soil_type: Mapped[str] = mapped_column(String(80), default="Franco Arcilloso", nullable=False)
    irrigation_type: Mapped[str] = mapped_column(
        String(80), default="Inundación controlada (Poza)", nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), default="OPTIMAL", nullable=False, index=True
    )  # OPTIMAL | WARNING | CRITICAL
    polygon_geojson: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    farmer: Mapped["Farmer"] = relationship("Farmer", back_populates="plots")
    crops: Mapped[List["Crop"]] = relationship(
        "Crop", back_populates="plot", cascade="all, delete-orphan"
    )
    devices: Mapped[List["Device"]] = relationship(
        "Device", back_populates="plot", cascade="all, delete-orphan"
    )
    sensor_readings: Mapped[List["SensorReading"]] = relationship(
        "SensorReading", back_populates="plot", cascade="all, delete-orphan"
    )
    inspections: Mapped[List["Inspection"]] = relationship(
        "Inspection", back_populates="plot", cascade="all, delete-orphan"
    )
    alerts: Mapped[List["Alert"]] = relationship(
        "Alert", back_populates="plot", cascade="all, delete-orphan"
    )


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plot_id: Mapped[int] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variety: Mapped[str] = mapped_column(String(120), nullable=False)
    phenological_stage: Mapped[str] = mapped_column(
        String(60), default="VEGETATIVE", nullable=False
    )  # GERMINATION | VEGETATIVE | TILLERING | PANICLE_INITIATION | FLOWERING | MATURATION | HARVESTED
    sowing_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_harvest_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    estimated_yield_tons: Mapped[float] = mapped_column(Float, default=8.5, nullable=False)
    health_score: Mapped[float] = mapped_column(Float, default=95.0, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="ACTIVE", nullable=False
    )  # ACTIVE | AT_RISK | HARVESTED
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    plot: Mapped["Plot"] = relationship("Plot", back_populates="crops")
    inspections: Mapped[List["Inspection"]] = relationship("Inspection", back_populates="crop")
