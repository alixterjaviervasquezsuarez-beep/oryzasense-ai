from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_farmer, get_db, require_farmer_or_admin
from app.models.agriculture import Farmer
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.system import ReportGenerateRequest, ReportResponse
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reportes PDF/XLSX"])


@router.get("", response_model=PaginatedResponse[ReportResponse])
def list_reports(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    is_admin = user.role and user.role.name.upper() == "ADMIN"
    items, total = ReportService(db).list_reports(
        user_id=None if is_admin else user.id, skip=skip, limit=limit
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def generate_report(
    payload: ReportGenerateRequest,
    user: User = Depends(require_farmer_or_admin),
    farmer: Optional[Farmer] = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    return ReportService(db).generate_report(
        req=payload,
        user_id=user.id,
        user_name=user.full_name,
        scoped_farmer_id=farmer.id if farmer else None,
    )


@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    is_admin = user.role and user.role.name.upper() == "ADMIN"
    report = ReportService(db).get_report_file(
        report_id, scoped_user_id=None if is_admin else user.id
    )
    media_type = (
        "application/pdf"
        if report.file_format == "PDF"
        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    return FileResponse(
        path=report.file_path,
        media_type=media_type,
        filename=Path(report.file_path).name,
    )


@router.delete("/{report_id}", response_model=MessageResponse)
def delete_report(
    report_id: int,
    user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    is_admin = user.role and user.role.name.upper() == "ADMIN"
    ReportService(db).delete_report(
        report_id, scoped_user_id=None if is_admin else user.id
    )
    return MessageResponse(message="Reporte eliminado correctamente")
