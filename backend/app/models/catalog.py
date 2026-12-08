from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.diagnosis import Diagnosis


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Disease(Base):
    __tablename__ = "diseases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    common_name: Mapped[str] = mapped_column(String(150), nullable=False)
    scientific_name: Mapped[str] = mapped_column(String(180), nullable=False)
    pathogen_type: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # FUNGUS | BACTERIA | VIRUS | DEFICIENCY
    severity_level: Mapped[str] = mapped_column(
        String(30), default="HIGH", nullable=False
    )  # LOW | MODERATE | HIGH | CRITICAL
    symptoms: Mapped[str] = mapped_column(Text, nullable=False)
    favorable_conditions: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_treatment: Mapped[str] = mapped_column(Text, nullable=False)
    prevention_measures: Mapped[str] = mapped_column(Text, nullable=False)
    image_reference_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    diagnoses: Mapped[List["Diagnosis"]] = relationship("Diagnosis", back_populates="disease")


class Pest(Base):
    __tablename__ = "pests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    common_name: Mapped[str] = mapped_column(String(150), nullable=False)
    scientific_name: Mapped[str] = mapped_column(String(180), nullable=False)
    pest_type: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # INSECT | MITE | NEMATODE | MOLLUSK | RODENT
    damage_stage: Mapped[str] = mapped_column(String(120), nullable=False)
    severity_level: Mapped[str] = mapped_column(
        String(30), default="HIGH", nullable=False
    )  # LOW | MODERATE | HIGH | CRITICAL
    symptoms: Mapped[str] = mapped_column(Text, nullable=False)
    biological_control: Mapped[str] = mapped_column(Text, nullable=False)
    chemical_control: Mapped[str] = mapped_column(Text, nullable=False)
    monitoring_threshold: Mapped[str] = mapped_column(Text, nullable=False)
    image_reference_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    diagnoses: Mapped[List["Diagnosis"]] = relationship("Diagnosis", back_populates="pest")
