from datetime import date, datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMBase


class FarmerUserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    phone: Optional[str] = Field(default=None, max_length=30)


class FarmerCreate(BaseModel):
    user: FarmerUserCreate
    document_id: str = Field(min_length=6, max_length=30)
    farm_name: str = Field(min_length=2, max_length=180)
    region: str = Field(min_length=2, max_length=100)
    province: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    experience_years: int = Field(default=1, ge=0, le=90)


class FarmerUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    farm_name: Optional[str] = Field(default=None, min_length=2, max_length=180)
    region: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    experience_years: Optional[int] = Field(default=None, ge=0, le=90)


class FarmerResponse(ORMBase):
    id: int
    user_id: int
    document_id: str
    farm_name: str
    region: str
    province: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    experience_years: int
    created_at: datetime
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    plots_count: int = 0
    total_hectares: float = 0.0


class PlotCreate(BaseModel):
    farmer_id: Optional[int] = None
    code: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=150)
    area_hectares: float = Field(gt=0, le=10000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    soil_type: str = "Franco Arcilloso"
    irrigation_type: str = "Inundación controlada (Poza)"
    status: str = Field(default="OPTIMAL", pattern="^(OPTIMAL|WARNING|CRITICAL)$")
    polygon_geojson: Optional[Dict[str, Any]] = None


class PlotUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    area_hectares: Optional[float] = Field(default=None, gt=0, le=10000)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    soil_type: Optional[str] = None
    irrigation_type: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(OPTIMAL|WARNING|CRITICAL)$")
    polygon_geojson: Optional[Dict[str, Any]] = None


class PlotResponse(ORMBase):
    id: int
    farmer_id: int
    code: str
    name: str
    area_hectares: float
    latitude: float
    longitude: float
    soil_type: str
    irrigation_type: str
    status: str
    polygon_geojson: Optional[Dict[str, Any]] = None
    created_at: datetime
    farmer_name: Optional[str] = None
    farm_name: Optional[str] = None
    active_variety: Optional[str] = None
    devices_count: int = 0
    alerts_count: int = 0


class CropCreate(BaseModel):
    plot_id: int
    variety: str = Field(min_length=2, max_length=120)
    phenological_stage: str = "VEGETATIVE"
    sowing_date: date
    expected_harvest_date: Optional[date] = None
    estimated_yield_tons: float = Field(default=8.5, gt=0, le=50)
    health_score: float = Field(default=95.0, ge=0, le=100)
    status: str = Field(default="ACTIVE", pattern="^(ACTIVE|AT_RISK|HARVESTED)$")


class CropUpdate(BaseModel):
    variety: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phenological_stage: Optional[str] = None
    expected_harvest_date: Optional[date] = None
    estimated_yield_tons: Optional[float] = Field(default=None, gt=0, le=50)
    health_score: Optional[float] = Field(default=None, ge=0, le=100)
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|AT_RISK|HARVESTED)$")


class CropResponse(ORMBase):
    id: int
    plot_id: int
    variety: str
    phenological_stage: str
    sowing_date: date
    expected_harvest_date: Optional[date] = None
    estimated_yield_tons: float
    health_score: float
    status: str
    created_at: datetime
    plot_code: Optional[str] = None
    plot_name: Optional[str] = None
