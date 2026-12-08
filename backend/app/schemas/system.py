from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase


class AlertResponse(ORMBase):
    id: int
    plot_id: Optional[int] = None
    device_id: Optional[int] = None
    diagnosis_id: Optional[int] = None
    alert_type: str
    severity: str
    title: str
    message: str
    source_type: str
    is_read: bool
    is_resolved: bool
    resolved_by_user_id: Optional[int] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    plot_code: Optional[str] = None
    plot_name: Optional[str] = None
    device_uid: Optional[str] = None


class ReportGenerateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    report_type: str = Field(
        default="INSPECTIONS_SUMMARY",
        pattern="^(INSPECTIONS_SUMMARY|TELEMETRY_AUDIT|PHYTOSANITARY_STATUS|PLOT_PERFORMANCE)$",
    )
    file_format: str = Field(default="PDF", pattern="^(PDF|XLSX)$")
    plot_id: Optional[int] = None
    source_type: Optional[str] = None


class ReportResponse(ORMBase):
    id: int
    generated_by_user_id: int
    title: str
    report_type: str
    file_format: str
    download_url: str
    filters_applied: Optional[Dict[str, Any]] = None
    status: str
    created_at: datetime
    generated_by_name: Optional[str] = None


class ActivityLogResponse(ORMBase):
    id: int
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime


class InspectionChartPoint(BaseModel):
    date: str
    healthy: int
    diseased: int
    pests: int
    total: int


class PathologyDistributionPoint(BaseModel):
    name: str
    count: int
    category: str


class MapPinSummary(BaseModel):
    id: int
    pin_number: int
    code: str
    name: str
    farmer_name: str
    latitude: float
    longitude: float
    area_hectares: float
    status: str
    variety: Optional[str] = None
    health_score: Optional[float] = None
    online_devices: int
    active_alerts: int
    polygon_geojson: Optional[Dict[str, Any]] = None


class DashboardSummaryResponse(BaseModel):
    total_farmers: int
    total_plots: int
    total_hectares: float
    active_crops: int
    online_devices: int
    total_devices: int
    unresolved_alerts: int
    critical_alerts: int
    total_inspections: int
    avg_health_score: float
    inspections_series: List[InspectionChartPoint]
    pathology_distribution: List[PathologyDistributionPoint]
    map_pins: List[MapPinSummary]
    recent_alerts: List[AlertResponse]
