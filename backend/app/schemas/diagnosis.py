from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.schemas.common import ORMBase


class BoundingBoxSchema(BaseModel):
    x: int
    y: int
    w: int
    h: int
    label: str
    confidence: float
    color: str = "#ef4444"


class InspectionImageResponse(ORMBase):
    id: int
    original_url: str
    processed_url: str
    width: int
    height: int
    file_size_bytes: int
    mime_type: str
    uploaded_at: datetime


class DiagnosisResponse(ORMBase):
    id: int
    inspection_id: int
    image_id: int
    disease_id: Optional[int] = None
    pest_id: Optional[int] = None
    detected_label: str
    category: str
    confidence: float
    severity: str
    affected_area_pct: float
    bounding_boxes: List[BoundingBoxSchema]
    ai_engine_mode: str
    model_version: str
    recommendations: str
    diagnosed_at: datetime


class InspectionResponse(ORMBase):
    id: int
    plot_id: int
    crop_id: Optional[int] = None
    requested_by_user_id: int
    inspection_code: str
    capture_source: str
    notes: Optional[str] = None
    status: str
    inspected_at: datetime
    plot_code: Optional[str] = None
    plot_name: Optional[str] = None
    crop_variety: Optional[str] = None
    requested_by_name: Optional[str] = None
    images: List[InspectionImageResponse] = []
    diagnoses: List[DiagnosisResponse] = []


class DemoSampleResponse(BaseModel):
    key: str
    name: str
    description: str
    expected_condition: str
    image_url: str
