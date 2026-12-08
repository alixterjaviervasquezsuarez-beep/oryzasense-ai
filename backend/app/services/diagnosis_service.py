import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestException, NotFoundException
from app.integrations.ai_engine import get_ai_engine
from app.models.catalog import Disease, Pest
from app.models.diagnosis import Diagnosis, Inspection, InspectionImage
from app.models.system import Alert
from app.repositories.agriculture_repo import AgricultureRepository
from app.repositories.diagnosis_repo import DiagnosisRepository
from app.repositories.system_repo import SystemRepository
from app.schemas.diagnosis import (
    BoundingBoxSchema,
    DemoSampleResponse,
    DiagnosisResponse,
    InspectionImageResponse,
    InspectionResponse,
)
from app.services.ws_manager import ws_manager

DEMO_SAMPLES = [
    {
        "key": "pyricularia",
        "name": "Muestra 1: Lesiones Añublo (Pyricularia)",
        "description": "Hoja de arroz variedad INIA 509 con lesiones necróticas fusiformes.",
        "expected_condition": "Pyricularia oryzae",
        "filename": "sample_pyricularia_01.png",
    },
    {
        "key": "bipolaris",
        "name": "Muestra 2: Mancha Parda (Bipolaris)",
        "description": "Manchas circulares color marrón chocolate en lámina foliar.",
        "expected_condition": "Bipolaris oryzae",
        "filename": "sample_bipolaris_03.png",
    },
    {
        "key": "rhizoctonia",
        "name": "Muestra 3: Tizón de la Vaina (Rhizoctonia)",
        "description": "Lesiones elipsoidales blanco-grisáceas cerca de la vaina.",
        "expected_condition": "Rhizoctonia solani",
        "filename": "sample_rhizoctonia_04.png",
    },
    {
        "key": "sogata",
        "name": "Muestra 4: Daño por Sogata (Tagosodes)",
        "description": "Presencia de insecto vector Sogata del Arroz en hoja central.",
        "expected_condition": "Tagosodes orizicolus",
        "filename": "sample_sogata_05.png",
    },
    {
        "key": "healthy",
        "name": "Muestra 5: Hoja Sana de Control",
        "description": "Lámina foliar sana sin síntomas patológicos visibles.",
        "expected_condition": "Hoja Sana",
        "filename": "sample_healthy_02.png",
    },
]


class DiagnosisService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = DiagnosisRepository(db)
        self.ag_repo = AgricultureRepository(db)
        self.system_repo = SystemRepository(db)

    @staticmethod
    def _serialize_inspection(insp: Inspection) -> InspectionResponse:
        return InspectionResponse(
            id=insp.id,
            plot_id=insp.plot_id,
            crop_id=insp.crop_id,
            requested_by_user_id=insp.requested_by_user_id,
            inspection_code=insp.inspection_code,
            capture_source=insp.capture_source,
            notes=insp.notes,
            status=insp.status,
            inspected_at=insp.inspected_at,
            plot_code=insp.plot.code if insp.plot else None,
            plot_name=insp.plot.name if insp.plot else None,
            crop_variety=insp.crop.variety if insp.crop else None,
            requested_by_name=insp.requested_by.full_name if insp.requested_by else None,
            images=[InspectionImageResponse.model_validate(img) for img in insp.images],
            diagnoses=[
                DiagnosisResponse(
                    id=d.id,
                    inspection_id=d.inspection_id,
                    image_id=d.image_id,
                    disease_id=d.disease_id,
                    pest_id=d.pest_id,
                    detected_label=d.detected_label,
                    category=d.category,
                    confidence=d.confidence,
                    severity=d.severity,
                    affected_area_pct=d.affected_area_pct,
                    bounding_boxes=[BoundingBoxSchema(**b) for b in (d.bounding_boxes or [])],
                    ai_engine_mode=d.ai_engine_mode,
                    model_version=d.model_version,
                    recommendations=d.recommendations,
                    diagnosed_at=d.diagnosed_at,
                )
                for d in insp.diagnoses
            ],
        )

    def list_demo_samples(self) -> List[DemoSampleResponse]:
        return [
            DemoSampleResponse(
                key=item["key"],
                name=item["name"],
                description=item["description"],
                expected_condition=item["expected_condition"],
                image_url=f"/uploads/samples/{item['filename']}",
            )
            for item in DEMO_SAMPLES
        ]

    def list_inspections(
        self,
        farmer_id: Optional[int],
        plot_id: Optional[int],
        category: Optional[str],
        skip: int,
        limit: int,
    ):
        items, total = self.repo.list_inspections(
            farmer_id=farmer_id, plot_id=plot_id, category=category, skip=skip, limit=limit
        )
        return [self._serialize_inspection(i) for i in items], total

    def get_inspection(
        self, inspection_id: int, farmer_id: Optional[int]
    ) -> InspectionResponse:
        insp = self.repo.get_inspection(inspection_id, farmer_id=farmer_id)
        if not insp:
            raise NotFoundException("Inspección", inspection_id)
        return self._serialize_inspection(insp)

    async def run_inspection(
        self,
        plot_id: int,
        crop_id: Optional[int],
        capture_source: str,
        notes: Optional[str],
        file: Optional[UploadFile],
        demo_sample_key: Optional[str],
        user_id: int,
        scoped_farmer_id: Optional[int],
    ) -> InspectionResponse:
        plot = self.ag_repo.get_plot(plot_id, farmer_id=scoped_farmer_id)
        if not plot:
            raise NotFoundException("Parcela", plot_id)

        if crop_id:
            crop = self.ag_repo.get_crop(crop_id, farmer_id=scoped_farmer_id)
            if not crop:
                raise NotFoundException("Cultivo", crop_id)

        settings.ensure_directories()
        upload_root = Path(settings.UPLOAD_DIR)
        unique_id = uuid.uuid4().hex[:10]

        if file and file.filename:
            ext = Path(file.filename).suffix.lower() or ".png"
            if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
                raise BadRequestException("Formato de imagen no soportado. Use PNG, JPG o WEBP.")
            orig_filename = f"insp_{unique_id}{ext}"
            orig_path = upload_root / "originals" / orig_filename
            with orig_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            hint = file.filename
            mime_type = file.content_type or "image/png"
        elif demo_sample_key:
            sample = next((s for s in DEMO_SAMPLES if s["key"] == demo_sample_key), None)
            if not sample:
                raise BadRequestException("Muestra de demostración inválida")
            sample_src = upload_root / "samples" / sample["filename"]
            if not sample_src.exists():
                raise NotFoundException("Imagen de muestra", sample["filename"])
            orig_filename = f"demo_{unique_id}_{sample['filename']}"
            orig_path = upload_root / "originals" / orig_filename
            shutil.copy2(sample_src, orig_path)
            hint = sample["key"]
            mime_type = "image/png"
        else:
            raise BadRequestException(
                "Debe subir una imagen foliar o seleccionar una muestra de demostración."
            )

        proc_filename = f"proc_{Path(orig_filename).stem}.png"
        proc_path = upload_root / "processed" / proc_filename

        engine = get_ai_engine()
        result = engine.analyze(orig_path, proc_path, filename_hint=hint)

        # Match catalog disease or pest if applicable
        disease_id = None
        pest_id = None
        if result.catalog_code:
            disease = self.db.query(Disease).filter(Disease.code == result.catalog_code).first()
            if disease:
                disease_id = disease.id
            else:
                pest = self.db.query(Pest).filter(Pest.code == result.catalog_code).first()
                if pest:
                    pest_id = pest.id

        from PIL import Image

        with Image.open(orig_path) as im:
            width, height = im.size

        now = datetime.now(timezone.utc)
        insp_code = f"INSP-{now.strftime('%Y%m%d')}-{unique_id[:5].upper()}"
        inspection = Inspection(
            plot_id=plot.id,
            crop_id=crop_id,
            requested_by_user_id=user_id,
            inspection_code=insp_code,
            capture_source=capture_source.upper(),
            notes=notes,
            status="COMPLETED",
            inspected_at=now,
        )
        self.db.add(inspection)
        self.db.flush()

        image_row = InspectionImage(
            inspection_id=inspection.id,
            original_path=str(orig_path),
            original_url=f"/uploads/originals/{orig_filename}",
            processed_path=str(proc_path),
            processed_url=f"/uploads/processed/{proc_filename}",
            width=width,
            height=height,
            file_size_bytes=orig_path.stat().st_size,
            mime_type=mime_type,
            uploaded_at=now,
        )
        self.db.add(image_row)
        self.db.flush()

        diagnosis = Diagnosis(
            inspection_id=inspection.id,
            image_id=image_row.id,
            disease_id=disease_id,
            pest_id=pest_id,
            detected_label=result.detected_label,
            category=result.category,
            confidence=result.confidence,
            severity=result.severity,
            affected_area_pct=result.affected_area_pct,
            bounding_boxes=[
                {
                    "x": b.x,
                    "y": b.y,
                    "w": b.w,
                    "h": b.h,
                    "label": b.label,
                    "confidence": b.confidence,
                    "color": b.color,
                }
                for b in result.bounding_boxes
            ],
            ai_engine_mode=result.ai_engine_mode,
            model_version=result.model_version,
            recommendations=result.recommendations,
            diagnosed_at=now,
        )
        self.db.add(diagnosis)
        self.db.flush()

        # Automatically generate alert & update plot status for MODERATE/HIGH/CRITICAL pathologies
        if result.category in {"DISEASE", "PEST"}:
            alert_type = "DISEASE_DETECTED" if result.category == "DISEASE" else "PEST_DETECTED"
            alert_sev = "CRITICAL" if result.severity == "CRITICAL" else "HIGH" if result.severity == "HIGH" else "WARNING"
            alert = Alert(
                plot_id=plot.id,
                diagnosis_id=diagnosis.id,
                alert_type=alert_type,
                severity=alert_sev,
                title=f"Detección IA en {plot.code}: {result.detected_label}",
                message=f"Confianza {int(result.confidence * 100)}% | Área afectada: {result.affected_area_pct}%. {result.recommendations}",
                source_type="AI_ENGINE",
                is_read=False,
                is_resolved=False,
                created_at=now,
            )
            self.db.add(alert)
            if result.severity == "CRITICAL":
                plot.status = "CRITICAL"
            elif plot.status == "OPTIMAL" and result.severity in {"HIGH", "MODERATE"}:
                plot.status = "WARNING"

        self.db.commit()
        self.system_repo.log_activity(
            user_id=user_id,
            action="RUN_DIAGNOSIS",
            entity_type="INSPECTION",
            entity_id=str(inspection.id),
            details={
                "inspection_code": insp_code,
                "detected_label": result.detected_label,
                "confidence": result.confidence,
            },
        )

        if result.category in {"DISEASE", "PEST"}:
            await ws_manager.broadcast(
                "alert_created",
                {
                    "plot_id": plot.id,
                    "plot_code": plot.code,
                    "severity": result.severity,
                    "title": f"Detección IA en {plot.code}: {result.detected_label}",
                    "source_type": "AI_ENGINE",
                    "created_at": now.isoformat(),
                },
            )

        created = self.repo.get_inspection(inspection.id)
        return self._serialize_inspection(created)  # type: ignore[arg-type]
