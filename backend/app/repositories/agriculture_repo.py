from typing import List, Optional, Tuple

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.agriculture import Crop, Farmer, Plot
from app.models.user import User


class AgricultureRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # Farmers
    def list_farmers(
        self, search: Optional[str] = None, skip: int = 0, limit: int = 50
    ) -> Tuple[List[Farmer], int]:
        query = self.db.query(Farmer).options(
            joinedload(Farmer.user), joinedload(Farmer.plots)
        )
        if search:
            like = f"%{search}%"
            query = query.join(Farmer.user).filter(
                or_(
                    Farmer.farm_name.ilike(like),
                    Farmer.region.ilike(like),
                    Farmer.document_id.ilike(like),
                    User.full_name.ilike(like),
                    User.email.ilike(like),
                )
            )
        total = query.count()
        items = query.order_by(Farmer.id.desc()).offset(skip).limit(limit).all()
        return items, total

    def get_farmer(self, farmer_id: int) -> Optional[Farmer]:
        return (
            self.db.query(Farmer)
            .options(joinedload(Farmer.user), joinedload(Farmer.plots))
            .filter(Farmer.id == farmer_id)
            .first()
        )

    # Plots
    def list_plots(
        self,
        farmer_id: Optional[int] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Plot], int]:
        query = self.db.query(Plot).options(
            joinedload(Plot.farmer).joinedload(Farmer.user),
            joinedload(Plot.crops),
            joinedload(Plot.devices),
            joinedload(Plot.alerts),
        )
        if farmer_id is not None:
            query = query.filter(Plot.farmer_id == farmer_id)
        if status:
            query = query.filter(Plot.status == status.upper())
        if search:
            like = f"%{search}%"
            query = query.filter(or_(Plot.name.ilike(like), Plot.code.ilike(like)))
        total = query.count()
        items = query.order_by(Plot.id.asc()).offset(skip).limit(limit).all()
        return items, total

    def get_plot(self, plot_id: int, farmer_id: Optional[int] = None) -> Optional[Plot]:
        query = (
            self.db.query(Plot)
            .options(
                joinedload(Plot.farmer).joinedload(Farmer.user),
                joinedload(Plot.crops),
                joinedload(Plot.devices),
                joinedload(Plot.alerts),
            )
            .filter(Plot.id == plot_id)
        )
        if farmer_id is not None:
            query = query.filter(Plot.farmer_id == farmer_id)
        return query.first()

    # Crops
    def list_crops(
        self,
        farmer_id: Optional[int] = None,
        plot_id: Optional[int] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Crop], int]:
        query = self.db.query(Crop).options(joinedload(Crop.plot))
        if farmer_id is not None:
            query = query.join(Crop.plot).filter(Plot.farmer_id == farmer_id)
        if plot_id is not None:
            query = query.filter(Crop.plot_id == plot_id)
        if status:
            query = query.filter(Crop.status == status.upper())
        total = query.count()
        items = query.order_by(Crop.id.desc()).offset(skip).limit(limit).all()
        return items, total

    def get_crop(self, crop_id: int, farmer_id: Optional[int] = None) -> Optional[Crop]:
        query = self.db.query(Crop).options(joinedload(Crop.plot)).filter(Crop.id == crop_id)
        if farmer_id is not None:
            query = query.join(Crop.plot).filter(Plot.farmer_id == farmer_id)
        return query.first()
