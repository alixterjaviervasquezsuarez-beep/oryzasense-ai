from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.agriculture import Crop, Plot
    from app.models.catalog import Disease, Pest
    from app.models.system import Alert
    from app.models.user import User


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Inspection(Base):
    __tablename__ = "inspections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plot_id: Mapped[int] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crop_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("crops.id", ondelete="SET NULL"), nullable=True
    )
    requested_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    inspection_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    capture_source: Mapped[str] = mapped_column(
        String(40), default="UPLOAD", nullable=False
    )  # UPLOAD | RASPBERRY_CAM | DRONE | DEMO
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), default="COMPLETED", nullable=False
    )  # PENDING | PROCESSING | COMPLETED | FAILED
    inspected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    plot: Mapped["Plot"] = relationship("Plot", back_populates="inspections")
    crop: Mapped[Optional["Crop"]] = relationship("Crop", back_populates="inspections")
    requested_by: Mapped["User"] = relationship("User", back_populates="inspections")
    images: Mapped[List["InspectionImage"]] = relationship(
        "InspectionImage", back_populates="inspection", cascade="all, delete-orphan"
    )
    diagnoses: Mapped[List["Diagnosis"]] = relationship(
        "Diagnosis", back_populates="inspection", cascade="all, delete-orphan"
    )


class InspectionImage(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(
        ForeignKey("inspections.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_path: Mapped[str] = mapped_column(String(500), nullable=False)
    original_url: Mapped[str] = mapped_column(String(500), nullable=False)
    processed_path: Mapped[str] = mapped_column(String(500), nullable=False)
    processed_url: Mapped[str] = mapped_column(String(500), nullable=False)
    width: Mapped[int] = mapped_column(Integer, default=800, nullable=False)
    height: Mapped[int] = mapped_column(Integer, default=600, nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(80), default="image/png", nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    inspection: Mapped["Inspection"] = relationship("Inspection", back_populates="images")
    diagnoses: Mapped[List["Diagnosis"]] = relationship("Diagnosis", back_populates="image")


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(
        ForeignKey("inspections.id", ondelete="CASCADE"), nullable=False, index=True
    )
    image_id: Mapped[int] = mapped_column(
        ForeignKey("images.id", ondelete="CASCADE"), nullable=False
    )
    disease_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("diseases.id", ondelete="SET NULL"), nullable=True
    )
    pest_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("pests.id", ondelete="SET NULL"), nullable=True
    )
    detected_label: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    category: Mapped[str] = mapped_column(
        String(40), nullable=False, index=True
    )  # DISEASE | PEST | HEALTHY | NUTRIENT_DEFICIENCY
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(
        String(30), default="MODERATE", nullable=False, index=True
    )  # NONE | LOW | MODERATE | HIGH | CRITICAL
    affected_area_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    bounding_boxes: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    ai_engine_mode: Mapped[str] = mapped_column(String(30), default="demo", nullable=False)
    model_version: Mapped[str] = mapped_column(
        String(60), default="oryzasense-demo-v1", nullable=False
    )
    recommendations: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    inspection: Mapped["Inspection"] = relationship("Inspection", back_populates="diagnoses")
    image: Mapped["InspectionImage"] = relationship("InspectionImage", back_populates="diagnoses")
    disease: Mapped[Optional["Disease"]] = relationship("Disease", back_populates="diagnoses")
    pest: Mapped[Optional["Pest"]] = relationship("Pest", back_populates="diagnoses")
    alerts: Mapped[List["Alert"]] = relationship("Alert", back_populates="diagnosis")
