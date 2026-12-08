from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.catalog import Disease, Pest
from app.repositories.catalog_repo import CatalogRepository
from app.repositories.system_repo import SystemRepository
from app.schemas.catalog import (
    DiseaseCreate,
    DiseaseResponse,
    DiseaseUpdate,
    PestCreate,
    PestResponse,
    PestUpdate,
)


class CatalogService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CatalogRepository(db)
        self.system_repo = SystemRepository(db)

    def list_diseases(self, search: Optional[str], skip: int, limit: int):
        items, total = self.repo.list_diseases(search=search, skip=skip, limit=limit)
        return [DiseaseResponse.model_validate(d) for d in items], total

    def create_disease(self, payload: DiseaseCreate, actor_id: int) -> DiseaseResponse:
        if self.db.query(Disease).filter(Disease.code == payload.code).first():
            raise ConflictException(f"Ya existe una enfermedad con código {payload.code}")
        disease = Disease(**payload.model_dump())
        self.db.add(disease)
        self.db.commit()
        self.db.refresh(disease)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_DISEASE",
            entity_type="DISEASE",
            entity_id=str(disease.id),
            details={"code": disease.code},
        )
        return DiseaseResponse.model_validate(disease)

    def update_disease(
        self, disease_id: int, payload: DiseaseUpdate, actor_id: int
    ) -> DiseaseResponse:
        disease = self.db.query(Disease).filter(Disease.id == disease_id).first()
        if not disease:
            raise NotFoundException("Enfermedad", disease_id)
        for field, val in payload.model_dump(exclude_unset=True).items():
            setattr(disease, field, val)
        self.db.commit()
        self.db.refresh(disease)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_DISEASE",
            entity_type="DISEASE",
            entity_id=str(disease_id),
        )
        return DiseaseResponse.model_validate(disease)

    def delete_disease(self, disease_id: int, actor_id: int) -> None:
        disease = self.db.query(Disease).filter(Disease.id == disease_id).first()
        if not disease:
            raise NotFoundException("Enfermedad", disease_id)
        self.db.delete(disease)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_DISEASE",
            entity_type="DISEASE",
            entity_id=str(disease_id),
        )

    def list_pests(self, search: Optional[str], skip: int, limit: int):
        items, total = self.repo.list_pests(search=search, skip=skip, limit=limit)
        return [PestResponse.model_validate(p) for p in items], total

    def create_pest(self, payload: PestCreate, actor_id: int) -> PestResponse:
        if self.db.query(Pest).filter(Pest.code == payload.code).first():
            raise ConflictException(f"Ya existe una plaga con código {payload.code}")
        pest = Pest(**payload.model_dump())
        self.db.add(pest)
        self.db.commit()
        self.db.refresh(pest)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_PEST",
            entity_type="PEST",
            entity_id=str(pest.id),
            details={"code": pest.code},
        )
        return PestResponse.model_validate(pest)

    def update_pest(self, pest_id: int, payload: PestUpdate, actor_id: int) -> PestResponse:
        pest = self.db.query(Pest).filter(Pest.id == pest_id).first()
        if not pest:
            raise NotFoundException("Plaga", pest_id)
        for field, val in payload.model_dump(exclude_unset=True).items():
            setattr(pest, field, val)
        self.db.commit()
        self.db.refresh(pest)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_PEST",
            entity_type="PEST",
            entity_id=str(pest_id),
        )
        return PestResponse.model_validate(pest)

    def delete_pest(self, pest_id: int, actor_id: int) -> None:
        pest = self.db.query(Pest).filter(Pest.id == pest_id).first()
        if not pest:
            raise NotFoundException("Plaga", pest_id)
        self.db.delete(pest)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_PEST",
            entity_type="PEST",
            entity_id=str(pest_id),
        )
