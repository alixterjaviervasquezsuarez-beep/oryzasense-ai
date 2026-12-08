from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.security import hash_password
from app.models.agriculture import Crop, Farmer, Plot
from app.models.user import User
from app.repositories.agriculture_repo import AgricultureRepository
from app.repositories.system_repo import SystemRepository
from app.repositories.user_repo import UserRepository
from app.schemas.agriculture import (
    CropCreate,
    CropResponse,
    CropUpdate,
    FarmerCreate,
    FarmerResponse,
    FarmerUpdate,
    PlotCreate,
    PlotResponse,
    PlotUpdate,
)


class AgricultureService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = AgricultureRepository(db)
        self.user_repo = UserRepository(db)
        self.system_repo = SystemRepository(db)

    @staticmethod
    def _serialize_farmer(farmer: Farmer) -> FarmerResponse:
        total_ha = round(sum(p.area_hectares for p in farmer.plots), 2)
        return FarmerResponse(
            id=farmer.id,
            user_id=farmer.user_id,
            document_id=farmer.document_id,
            farm_name=farmer.farm_name,
            region=farmer.region,
            province=farmer.province,
            district=farmer.district,
            address=farmer.address,
            experience_years=farmer.experience_years,
            created_at=farmer.created_at,
            full_name=farmer.user.full_name if farmer.user else None,
            email=farmer.user.email if farmer.user else None,
            phone=farmer.user.phone if farmer.user else None,
            is_active=farmer.user.is_active if farmer.user else None,
            plots_count=len(farmer.plots),
            total_hectares=total_ha,
        )

    @staticmethod
    def _serialize_plot(plot: Plot) -> PlotResponse:
        active_crop = next((c for c in plot.crops if c.status != "HARVESTED"), None)
        active_alerts = sum(1 for a in plot.alerts if not a.is_resolved)
        return PlotResponse(
            id=plot.id,
            farmer_id=plot.farmer_id,
            code=plot.code,
            name=plot.name,
            area_hectares=plot.area_hectares,
            latitude=plot.latitude,
            longitude=plot.longitude,
            soil_type=plot.soil_type,
            irrigation_type=plot.irrigation_type,
            status=plot.status,
            polygon_geojson=plot.polygon_geojson,
            created_at=plot.created_at,
            farmer_name=plot.farmer.user.full_name if plot.farmer and plot.farmer.user else None,
            farm_name=plot.farmer.farm_name if plot.farmer else None,
            active_variety=active_crop.variety if active_crop else None,
            devices_count=len(plot.devices),
            alerts_count=active_alerts,
        )

    @staticmethod
    def _serialize_crop(crop: Crop) -> CropResponse:
        return CropResponse(
            id=crop.id,
            plot_id=crop.plot_id,
            variety=crop.variety,
            phenological_stage=crop.phenological_stage,
            sowing_date=crop.sowing_date,
            expected_harvest_date=crop.expected_harvest_date,
            estimated_yield_tons=crop.estimated_yield_tons,
            health_score=crop.health_score,
            status=crop.status,
            created_at=crop.created_at,
            plot_code=crop.plot.code if crop.plot else None,
            plot_name=crop.plot.name if crop.plot else None,
        )

    # Farmers
    def list_farmers(self, search: Optional[str], skip: int, limit: int):
        items, total = self.repo.list_farmers(search=search, skip=skip, limit=limit)
        return [self._serialize_farmer(f) for f in items], total

    def create_farmer(self, payload: FarmerCreate, actor_id: int) -> FarmerResponse:
        if self.user_repo.get_by_email(payload.user.email):
            raise ConflictException(f"Ya existe un usuario con el correo {payload.user.email}")
        if self.db.query(Farmer).filter(Farmer.document_id == payload.document_id).first():
            raise ConflictException(f"El documento {payload.document_id} ya está registrado")

        farmer_role = self.user_repo.get_role_by_name("FARMER")
        if not farmer_role:
            raise BadRequestException("Rol FARMER no configurado en el sistema")

        user = User(
            email=payload.user.email,
            hashed_password=hash_password(payload.user.password),
            full_name=payload.user.full_name,
            phone=payload.user.phone,
            is_active=True,
            role_id=farmer_role.id,
        )
        self.db.add(user)
        self.db.flush()

        farmer = Farmer(
            user_id=user.id,
            document_id=payload.document_id,
            farm_name=payload.farm_name,
            region=payload.region,
            province=payload.province,
            district=payload.district,
            address=payload.address,
            experience_years=payload.experience_years,
        )
        self.db.add(farmer)
        self.db.commit()
        created = self.repo.get_farmer(farmer.id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_FARMER",
            entity_type="FARMER",
            entity_id=str(farmer.id),
            details={"farm_name": farmer.farm_name},
        )
        return self._serialize_farmer(created)  # type: ignore[arg-type]

    def update_farmer(
        self, farmer_id: int, payload: FarmerUpdate, actor_id: int
    ) -> FarmerResponse:
        farmer = self.repo.get_farmer(farmer_id)
        if not farmer:
            raise NotFoundException("Agricultor", farmer_id)

        if payload.full_name is not None:
            farmer.user.full_name = payload.full_name
        if payload.phone is not None:
            farmer.user.phone = payload.phone
        if payload.is_active is not None:
            farmer.user.is_active = payload.is_active

        for field in ("farm_name", "region", "province", "district", "address", "experience_years"):
            val = getattr(payload, field)
            if val is not None:
                setattr(farmer, field, val)

        self.db.commit()
        updated = self.repo.get_farmer(farmer_id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_FARMER",
            entity_type="FARMER",
            entity_id=str(farmer_id),
        )
        return self._serialize_farmer(updated)  # type: ignore[arg-type]

    def delete_farmer(self, farmer_id: int, actor_id: int) -> None:
        farmer = self.repo.get_farmer(farmer_id)
        if not farmer:
            raise NotFoundException("Agricultor", farmer_id)
        user = farmer.user
        self.db.delete(farmer)
        if user:
            self.db.delete(user)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_FARMER",
            entity_type="FARMER",
            entity_id=str(farmer_id),
        )

    # Plots
    def list_plots(
        self,
        farmer_id: Optional[int],
        status: Optional[str],
        search: Optional[str],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_plots(
            farmer_id=farmer_id, status=status, search=search, skip=skip, limit=limit
        )
        return [self._serialize_plot(p) for p in items], total

    def create_plot(
        self, payload: PlotCreate, scoped_farmer_id: Optional[int], actor_id: int
    ) -> PlotResponse:
        target_farmer_id = scoped_farmer_id or payload.farmer_id
        if not target_farmer_id:
            raise BadRequestException("Debe especificar el agricultor propietario de la parcela")
        if not self.repo.get_farmer(target_farmer_id):
            raise NotFoundException("Agricultor", target_farmer_id)
        if self.db.query(Plot).filter(Plot.code == payload.code).first():
            raise ConflictException(f"Ya existe una parcela con el código {payload.code}")

        geojson = payload.polygon_geojson
        if not geojson:
            d = 0.0022
            lat, lon = payload.latitude, payload.longitude
            geojson = {
                "type": "Polygon",
                "coordinates": [
                    [[lon - d, lat - d], [lon + d, lat - d], [lon + d, lat + d], [lon - d, lat + d], [lon - d, lat - d]]
                ],
            }

        plot = Plot(
            farmer_id=target_farmer_id,
            code=payload.code,
            name=payload.name,
            area_hectares=payload.area_hectares,
            latitude=payload.latitude,
            longitude=payload.longitude,
            soil_type=payload.soil_type,
            irrigation_type=payload.irrigation_type,
            status=payload.status,
            polygon_geojson=geojson,
        )
        self.db.add(plot)
        self.db.commit()
        created = self.repo.get_plot(plot.id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_PLOT",
            entity_type="PLOT",
            entity_id=str(plot.id),
            details={"code": plot.code, "name": plot.name},
        )
        return self._serialize_plot(created)  # type: ignore[arg-type]

    def update_plot(
        self,
        plot_id: int,
        payload: PlotUpdate,
        scoped_farmer_id: Optional[int],
        actor_id: int,
    ) -> PlotResponse:
        plot = self.repo.get_plot(plot_id, farmer_id=scoped_farmer_id)
        if not plot:
            raise NotFoundException("Parcela", plot_id)

        for field in (
            "name",
            "area_hectares",
            "latitude",
            "longitude",
            "soil_type",
            "irrigation_type",
            "status",
            "polygon_geojson",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(plot, field, val)

        self.db.commit()
        updated = self.repo.get_plot(plot_id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_PLOT",
            entity_type="PLOT",
            entity_id=str(plot_id),
        )
        return self._serialize_plot(updated)  # type: ignore[arg-type]

    def delete_plot(
        self, plot_id: int, scoped_farmer_id: Optional[int], actor_id: int
    ) -> None:
        plot = self.repo.get_plot(plot_id, farmer_id=scoped_farmer_id)
        if not plot:
            raise NotFoundException("Parcela", plot_id)
        self.db.delete(plot)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_PLOT",
            entity_type="PLOT",
            entity_id=str(plot_id),
        )

    # Crops
    def list_crops(
        self,
        farmer_id: Optional[int],
        plot_id: Optional[int],
        status: Optional[str],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_crops(
            farmer_id=farmer_id, plot_id=plot_id, status=status, skip=skip, limit=limit
        )
        return [self._serialize_crop(c) for c in items], total

    def create_crop(
        self, payload: CropCreate, scoped_farmer_id: Optional[int], actor_id: int
    ) -> CropResponse:
        plot = self.repo.get_plot(payload.plot_id, farmer_id=scoped_farmer_id)
        if not plot:
            raise NotFoundException("Parcela", payload.plot_id)

        crop = Crop(
            plot_id=payload.plot_id,
            variety=payload.variety,
            phenological_stage=payload.phenological_stage,
            sowing_date=payload.sowing_date,
            expected_harvest_date=payload.expected_harvest_date,
            estimated_yield_tons=payload.estimated_yield_tons,
            health_score=payload.health_score,
            status=payload.status,
        )
        self.db.add(crop)
        self.db.commit()
        created = self.repo.get_crop(crop.id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="CREATE_CROP",
            entity_type="CROP",
            entity_id=str(crop.id),
            details={"variety": crop.variety, "plot_code": plot.code},
        )
        return self._serialize_crop(created)  # type: ignore[arg-type]

    def update_crop(
        self,
        crop_id: int,
        payload: CropUpdate,
        scoped_farmer_id: Optional[int],
        actor_id: int,
    ) -> CropResponse:
        crop = self.repo.get_crop(crop_id, farmer_id=scoped_farmer_id)
        if not crop:
            raise NotFoundException("Cultivo", crop_id)

        for field in (
            "variety",
            "phenological_stage",
            "expected_harvest_date",
            "estimated_yield_tons",
            "health_score",
            "status",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(crop, field, val)

        self.db.commit()
        updated = self.repo.get_crop(crop_id)
        self.system_repo.log_activity(
            user_id=actor_id,
            action="UPDATE_CROP",
            entity_type="CROP",
            entity_id=str(crop_id),
        )
        return self._serialize_crop(updated)  # type: ignore[arg-type]

    def delete_crop(
        self, crop_id: int, scoped_farmer_id: Optional[int], actor_id: int
    ) -> None:
        crop = self.repo.get_crop(crop_id, farmer_id=scoped_farmer_id)
        if not crop:
            raise NotFoundException("Cultivo", crop_id)
        self.db.delete(crop)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=actor_id,
            action="DELETE_CROP",
            entity_type="CROP",
            entity_id=str(crop_id),
        )
