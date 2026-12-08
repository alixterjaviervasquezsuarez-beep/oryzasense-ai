from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.diagnosis import DemoSampleResponse, InspectionResponse
from app.services.diagnosis_service import DiagnosisService

router = APIRouter(prefix="/diagnosis", tags=["Diagnóstico IA"])


@router.get("/demo-samples", response_model=List[DemoSampleResponse])
def get_demo_samples(
    _user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    return DiagnosisService(db).list_demo_samples()


@router.get("/inspections", response_model=PaginatedResponse[InspectionResponse])
def list_inspections(
    plot_id: Optional[int] = Query(default=None),
    category: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=30, ge=1, le=100),
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    items, total = DiagnosisService(db).list_inspections(
        farmer_id=farmer.id if farmer else None,
        plot_id=plot_id,
        category=category,
        skip=skip,
        limit=limit,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.get("/inspections/{inspection_id}", response_model=InspectionResponse)
def get_inspection(
    inspection_id: int,
    _user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return DiagnosisService(db).get_inspection(
        inspection_id, farmer_id=farmer.id if farmer else None
    )


@router.post(
    "/inspect",
    response_model=InspectionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def inspect_leaf(
    plot_id: int = Form(...),
    crop_id: Optional[int] = Form(default=None),
    capture_source: str = Form(default="UPLOAD"),
    notes: Optional[str] = Form(default=None),
    demo_sample_key: Optional[str] = Form(default=None),
    file: Optional[UploadFile] = File(default=None),
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return await DiagnosisService(db).run_inspection(
        plot_id=plot_id,
        crop_id=crop_id,
        capture_source=capture_source,
        notes=notes,
        file=file,
        demo_sample_key=demo_sample_key,
        user_id=user.id,
        scoped_farmer_id=farmer.id if farmer else None,
    )
