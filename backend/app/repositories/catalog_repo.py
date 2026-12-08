from typing import List, Optional, Tuple

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.catalog import Disease, Pest


class CatalogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_diseases(
        self, search: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> Tuple[List[Disease], int]:
        query = self.db.query(Disease)
        if search:
            like = f"%{search}%"
            query = query.filter(
                or_(
                    Disease.common_name.ilike(like),
                    Disease.scientific_name.ilike(like),
                    Disease.code.ilike(like),
                )
            )
        total = query.count()
        items = query.order_by(Disease.id.asc()).offset(skip).limit(limit).all()
        return items, total

    def list_pests(
        self, search: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> Tuple[List[Pest], int]:
        query = self.db.query(Pest)
        if search:
            like = f"%{search}%"
            query = query.filter(
                or_(
                    Pest.common_name.ilike(like),
                    Pest.scientific_name.ilike(like),
                    Pest.code.ilike(like),
                )
            )
        total = query.count()
        items = query.order_by(Pest.id.asc()).offset(skip).limit(limit).all()
        return items, total
