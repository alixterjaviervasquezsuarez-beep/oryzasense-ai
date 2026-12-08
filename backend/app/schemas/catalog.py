from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase


class DiseaseCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    common_name: str = Field(min_length=2, max_length=150)
    scientific_name: str = Field(min_length=2, max_length=180)
    pathogen_type: str = Field(pattern="^(FUNGUS|BACTERIA|VIRUS|DEFICIENCY)$")
    severity_level: str = Field(default="HIGH", pattern="^(LOW|MODERATE|HIGH|CRITICAL)$")
    symptoms: str
    favorable_conditions: str
    recommended_treatment: str
    prevention_measures: str
    image_reference_url: Optional[str] = None


class DiseaseUpdate(BaseModel):
    common_name: Optional[str] = None
    scientific_name: Optional[str] = None
    pathogen_type: Optional[str] = None
    severity_level: Optional[str] = None
    symptoms: Optional[str] = None
    favorable_conditions: Optional[str] = None
    recommended_treatment: Optional[str] = None
    prevention_measures: Optional[str] = None


class DiseaseResponse(ORMBase):
    id: int
    code: str
    common_name: str
    scientific_name: str
    pathogen_type: str
    severity_level: str
    symptoms: str
    favorable_conditions: str
    recommended_treatment: str
    prevention_measures: str
    image_reference_url: Optional[str] = None
    created_at: datetime


class PestCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    common_name: str = Field(min_length=2, max_length=150)
    scientific_name: str = Field(min_length=2, max_length=180)
    pest_type: str = Field(pattern="^(INSECT|MITE|NEMATODE|MOLLUSK|RODENT)$")
    damage_stage: str
    severity_level: str = Field(default="HIGH", pattern="^(LOW|MODERATE|HIGH|CRITICAL)$")
    symptoms: str
    biological_control: str
    chemical_control: str
    monitoring_threshold: str
    image_reference_url: Optional[str] = None


class PestUpdate(BaseModel):
    common_name: Optional[str] = None
    scientific_name: Optional[str] = None
    pest_type: Optional[str] = None
    damage_stage: Optional[str] = None
    severity_level: Optional[str] = None
    symptoms: Optional[str] = None
    biological_control: Optional[str] = None
    chemical_control: Optional[str] = None
    monitoring_threshold: Optional[str] = None


class PestResponse(ORMBase):
    id: int
    code: str
    common_name: str
    scientific_name: str
    pest_type: str
    damage_stage: str
    severity_level: str
    symptoms: str
    biological_control: str
    chemical_control: str
    monitoring_threshold: str
    image_reference_url: Optional[str] = None
    created_at: datetime
