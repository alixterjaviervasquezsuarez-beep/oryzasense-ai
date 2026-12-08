from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models.agriculture import Farmer
from app.repositories.agriculture_repo import AgricultureRepository
from app.repositories.diagnosis_repo import DiagnosisRepository
from app.repositories.iot_repo import IoTRepository
from app.repositories.system_repo import SystemRepository
from app.schemas.system import (
    DashboardSummaryResponse,
    InspectionChartPoint,
    MapPinSummary,
    PathologyDistributionPoint,
)
from app.services.alert_service import AlertService


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.ag_repo = AgricultureRepository(db)
        self.iot_repo = IoTRepository(db)
        self.diag_repo = DiagnosisRepository(db)
        self.sys_repo = SystemRepository(db)

    def get_summary(
        self,
        farmer_id: Optional[int] = None,
        source_type: Optional[str] = None,
    ) -> DashboardSummaryResponse:
        total_farmers = 1 if farmer_id is not None else self.db.query(Farmer).count()
        plots, total_plots = self.ag_repo.list_plots(farmer_id=farmer_id, limit=200)
        crops, _ = self.ag_repo.list_crops(farmer_id=farmer_id, limit=300)
        devices, total_devices = self.iot_repo.list_devices(
            farmer_id=farmer_id, source_type=source_type, limit=300
        )
        alerts, _ = self.sys_repo.list_alerts(
            farmer_id=farmer_id, source_type=source_type, limit=200
        )
        inspections, total_inspections = self.diag_repo.list_inspections(
            farmer_id=farmer_id, limit=200
        )

        total_hectares = round(sum(p.area_hectares for p in plots), 2)
        active_crops = [c for c in crops if c.status != "HARVESTED"]
        avg_health = (
            round(sum(c.health_score for c in active_crops) / len(active_crops), 1)
            if active_crops
            else 100.0
        )
        online_devices = sum(1 for d in devices if d.status == "ONLINE")
        unresolved = [a for a in alerts if not a.is_resolved]
        critical_alerts = sum(1 for a in unresolved if a.severity == "CRITICAL")

        # Build 7-day inspection time series for Recharts
        today = datetime.now(timezone.utc).date()
        series_map = {}
        for offset in range(6, -1, -1):
            d_str = (today - timedelta(days=offset)).strftime("%d/%m")
            series_map[d_str] = {"healthy": 0, "diseased": 0, "pests": 0}

        pathology_counts: Counter = Counter()
        pathology_cats: dict[str, str] = {}

        for insp in inspections:
            day_key = insp.inspected_at.strftime("%d/%m")
            for diag in insp.diagnoses:
                short_name = diag.detected_label.split("(")[0].strip()
                pathology_counts[short_name] += 1
                pathology_cats[short_name] = diag.category

                if day_key in series_map:
                    if diag.category == "HEALTHY":
                        series_map[day_key]["healthy"] += 1
                    elif diag.category == "PEST":
                        series_map[day_key]["pests"] += 1
                    else:
                        series_map[day_key]["diseased"] += 1

        inspections_series = [
            InspectionChartPoint(
                date=day,
                healthy=vals["healthy"],
                diseased=vals["diseased"],
                pests=vals["pests"],
                total=vals["healthy"] + vals["diseased"] + vals["pests"],
            )
            for day, vals in series_map.items()
        ]

        pathology_distribution = [
            PathologyDistributionPoint(
                name=name,
                count=count,
                category=pathology_cats.get(name, "DISEASE"),
            )
            for name, count in pathology_counts.most_common(6)
        ]

        # Build numbered Leaflet map pins
        devices_by_plot = defaultdict(list)
        for d in devices:
            devices_by_plot[d.plot_id].append(d)

        alerts_by_plot = defaultdict(int)
        for a in unresolved:
            if a.plot_id:
                alerts_by_plot[a.plot_id] += 1

        map_pins = []
        for idx, p in enumerate(plots, start=1):
            active_crop = next((c for c in p.crops if c.status != "HARVESTED"), None)
            online_cnt = sum(1 for d in devices_by_plot[p.id] if d.status == "ONLINE")
            map_pins.append(
                MapPinSummary(
                    id=p.id,
                    pin_number=idx,
                    code=p.code,
                    name=p.name,
                    farmer_name=p.farmer.user.full_name
                    if p.farmer and p.farmer.user
                    else "Productor",
                    latitude=p.latitude,
                    longitude=p.longitude,
                    area_hectares=p.area_hectares,
                    status=p.status,
                    variety=active_crop.variety if active_crop else None,
                    health_score=active_crop.health_score if active_crop else None,
                    online_devices=online_cnt,
                    active_alerts=alerts_by_plot[p.id],
                    polygon_geojson=p.polygon_geojson,
                )
            )

        recent_alerts = [AlertService.serialize_alert(a) for a in alerts[:6]]

        return DashboardSummaryResponse(
            total_farmers=total_farmers,
            total_plots=total_plots,
            total_hectares=total_hectares,
            active_crops=len(active_crops),
            online_devices=online_devices,
            total_devices=total_devices,
            unresolved_alerts=len(unresolved),
            critical_alerts=critical_alerts,
            total_inspections=total_inspections,
            avg_health_score=avg_health,
            inspections_series=inspections_series,
            pathology_distribution=pathology_distribution,
            map_pins=map_pins,
            recent_alerts=recent_alerts,
        )
