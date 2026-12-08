from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_admin, require_farmer_or_admin
from app.models.user import User
from app.schemas.catalog import (
    DiseaseCreate,
    DiseaseResponse,
    DiseaseUpdate,
    PestCreate,
    PestResponse,
    PestUpdate,
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/catalog", tags=["Catálogo Fitosanitario"])


@router.get("/diseases", response_model=PaginatedResponse[DiseaseResponse])
def list_diseases(
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    items, total = CatalogService(db).list_diseases(search=search, skip=skip, limit=limit)
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("/diseases", response_model=DiseaseResponse, status_code=status.HTTP_201_CREATED)
def create_disease(
    payload: DiseaseCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CatalogService(db).create_disease(payload, actor_id=admin.id)


@router.put("/diseases/{disease_id}", response_model=DiseaseResponse)
def update_disease(
    disease_id: int,
    payload: DiseaseUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CatalogService(db).update_disease(disease_id, payload, actor_id=admin.id)


@router.delete("/diseases/{disease_id}", response_model=MessageResponse)
def delete_disease(
    disease_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    CatalogService(db).delete_disease(disease_id, actor_id=admin.id)
    return MessageResponse(message="Enfermedad eliminada del catálogo")


@router.get("/pests", response_model=PaginatedResponse[PestResponse])
def list_pests(
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    _user: User = Depends(require_farmer_or_admin),
    db: Session = Depends(get_db),
):
    items, total = CatalogService(db).list_pests(search=search, skip=skip, limit=limit)
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.post("/pests", response_model=PestResponse, status_code=status.HTTP_201_CREATED)
def create_pest(
    payload: PestCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CatalogService(db).create_pest(payload, actor_id=admin.id)


@router.put("/pests/{pest_id}", response_model=PestResponse)
def update_pest(
    pest_id: int,
    payload: PestUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CatalogService(db).update_pest(pest_id, payload, actor_id=admin.id)


@router.delete("/pests/{pest_id}", response_model=MessageResponse)
def delete_pest(
    pest_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    CatalogService(db).delete_pest(pest_id, actor_id=admin.id)
    return MessageResponse(message="Plaga eliminada del catálogo")
