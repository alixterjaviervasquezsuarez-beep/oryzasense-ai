import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.models.system import Report
from app.repositories.agriculture_repo import AgricultureRepository
from app.repositories.diagnosis_repo import DiagnosisRepository
from app.repositories.iot_repo import IoTRepository
from app.repositories.system_repo import SystemRepository
from app.schemas.system import ReportGenerateRequest, ReportResponse


class ReportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.system_repo = SystemRepository(db)
        self.ag_repo = AgricultureRepository(db)
        self.iot_repo = IoTRepository(db)
        self.diag_repo = DiagnosisRepository(db)

    @staticmethod
    def _serialize_report(report: Report) -> ReportResponse:
        return ReportResponse(
            id=report.id,
            generated_by_user_id=report.generated_by_user_id,
            title=report.title,
            report_type=report.report_type,
            file_format=report.file_format,
            download_url=report.download_url,
            filters_applied=report.filters_applied,
            status=report.status,
            created_at=report.created_at,
            generated_by_name=report.generated_by.full_name if report.generated_by else None,
        )

    def list_reports(self, user_id: Optional[int], skip: int, limit: int):
        items, total = self.system_repo.list_reports(user_id=user_id, skip=skip, limit=limit)
        return [self._serialize_report(r) for r in items], total

    def get_report_file(self, report_id: int, scoped_user_id: Optional[int]) -> Report:
        query = self.db.query(Report).filter(Report.id == report_id)
        if scoped_user_id is not None:
            query = query.filter(Report.generated_by_user_id == scoped_user_id)
        report = query.first()
        if not report:
            raise NotFoundException("Reporte", report_id)
        if not Path(report.file_path).exists():
            raise NotFoundException("Archivo de reporte", report.file_path)
        return report

    def delete_report(self, report_id: int, scoped_user_id: Optional[int]) -> None:
        query = self.db.query(Report).filter(Report.id == report_id)
        if scoped_user_id is not None:
            query = query.filter(Report.generated_by_user_id == scoped_user_id)
        report = query.first()
        if not report:
            raise NotFoundException("Reporte", report_id)
        path = Path(report.file_path)
        if path.exists():
            path.unlink(missing_ok=True)
        self.db.delete(report)
        self.db.commit()

    def _collect_dataset(
        self,
        req: ReportGenerateRequest,
        scoped_farmer_id: Optional[int],
    ) -> tuple[List[str], List[List[str]]]:
        if req.report_type == "TELEMETRY_AUDIT":
            readings, _ = self.iot_repo.list_readings(
                farmer_id=scoped_farmer_id,
                source_type=req.source_type,
                plot_id=req.plot_id,
                limit=60,
            )
            headers = ["Fecha UTC", "Parcela", "Dispositivo", "Fuente", "Sensor", "Valor", "Estado"]
            rows = [
                [
                    r.recorded_at.strftime("%Y-%m-%d %H:%M"),
                    r.plot.code if r.plot else "-",
                    r.device.device_uid if r.device else "-",
                    r.source_type,
                    r.sensor.sensor_type if r.sensor else "-",
                    f"{r.value} {r.unit}",
                    r.quality_flag,
                ]
                for r in readings
            ]
            return headers, rows

        if req.report_type == "PLOT_PERFORMANCE":
            plots, _ = self.ag_repo.list_plots(farmer_id=scoped_farmer_id, limit=100)
            headers = ["Código", "Parcela", "Agricultor", "Área (ha)", "Estado", "Riego", "Variedad Activa"]
            rows = []
            for p in plots:
                if req.plot_id and p.id != req.plot_id:
                    continue
                active_crop = next((c for c in p.crops if c.status != "HARVESTED"), None)
                rows.append(
                    [
                        p.code,
                        p.name,
                        p.farmer.user.full_name if p.farmer and p.farmer.user else "-",
                        f"{p.area_hectares:.2f}",
                        p.status,
                        p.irrigation_type,
                        active_crop.variety if active_crop else "Sin cultivo activo",
                    ]
                )
            return headers, rows

        # Default: INSPECTIONS_SUMMARY or PHYTOSANITARY_STATUS
        inspections, _ = self.diag_repo.list_inspections(
            farmer_id=scoped_farmer_id, plot_id=req.plot_id, limit=60
        )
        headers = [
            "Código",
            "Fecha",
            "Parcela",
            "Fuente",
            "Diagnóstico IA",
            "Categoría",
            "Confianza",
            "Severidad",
        ]
        rows = []
        for insp in inspections:
            diag = insp.diagnoses[0] if insp.diagnoses else None
            rows.append(
                [
                    insp.inspection_code,
                    insp.inspected_at.strftime("%Y-%m-%d %H:%M"),
                    insp.plot.code if insp.plot else "-",
                    insp.capture_source,
                    diag.detected_label if diag else "Pendiente",
                    diag.category if diag else "-",
                    f"{int(diag.confidence * 100)}%" if diag else "-",
                    diag.severity if diag else "-",
                ]
            )
        return headers, rows

    def _build_pdf(
        self,
        output_path: Path,
        title: str,
        subtitle: str,
        headers: List[str],
        rows: List[List[str]],
    ) -> None:
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=28,
            rightMargin=28,
            topMargin=32,
            bottomMargin=28,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "OryzaTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#0f2d20"),
            spaceAfter=6,
        )
        sub_style = ParagraphStyle(
            "OryzaSub",
            parent=styles["Normal"],
            fontSize=9.5,
            textColor=colors.HexColor("#475569"),
            spaceAfter=14,
        )
        elements = [
            Paragraph("OryzaSense AI — Plataforma Agrícola Inteligente", title_style),
            Paragraph(f"<b>{title}</b><br/>{subtitle}", sub_style),
            Spacer(1, 6),
        ]

        data = [headers] + (rows if rows else [["Sin registros disponibles para los filtros aplicados"] + [""] * (len(headers) - 1)])
        table = Table(data, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#164230")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                    ("FONTSIZE", (0, 1), (-1, -1), 7.8),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f7f4")]),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(table)
        doc.build(elements)

    def _build_xlsx(
        self,
        output_path: Path,
        title: str,
        headers: List[str],
        rows: List[List[str]],
    ) -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = "OryzaSense Report"

        ws.append([f"OryzaSense AI — {title}"])
        ws["A1"].font = Font(bold=True, size=13, color="0F2D20")
        ws.append([f"Generado: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}"])
        ws.append([])

        ws.append(headers)
        header_fill = PatternFill(start_color="164230", end_color="164230", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=4, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for row in rows:
            ws.append(row)

        for col in ws.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=12)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)

        wb.save(output_path)

    def generate_report(
        self,
        req: ReportGenerateRequest,
        user_id: int,
        user_name: str,
        scoped_farmer_id: Optional[int],
    ) -> ReportResponse:
        settings.ensure_directories()
        headers, rows = self._collect_dataset(req, scoped_farmer_id)

        ts_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        short_id = uuid.uuid4().hex[:6]
        ext = "pdf" if req.file_format == "PDF" else "xlsx"
        filename = f"oryzasense_{req.report_type.lower()}_{ts_str}_{short_id}.{ext}"
        output_path = Path(settings.REPORTS_DIR) / filename

        subtitle = (
            f"Tipo: {req.report_type} | Generado por: {user_name} | "
            f"Fecha: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Registros: {len(rows)}"
        )

        if req.file_format == "PDF":
            self._build_pdf(output_path, req.title, subtitle, headers, rows)
        else:
            self._build_xlsx(output_path, req.title, headers, rows)

        report = Report(
            generated_by_user_id=user_id,
            title=req.title,
            report_type=req.report_type,
            file_format=req.file_format,
            file_path=str(output_path),
            download_url="",  # populated right after flush with ID
            filters_applied={
                "plot_id": req.plot_id,
                "source_type": req.source_type,
                "records_count": len(rows),
            },
            status="READY",
        )
        self.db.add(report)
        self.db.flush()
        report.download_url = f"{settings.API_V1_PREFIX}/reports/{report.id}/download"
        self.db.commit()
        self.db.refresh(report)

        self.system_repo.log_activity(
            user_id=user_id,
            action="EXPORT_REPORT",
            entity_type="REPORT",
            entity_id=str(report.id),
            details={"title": report.title, "format": report.file_format},
        )
        return self._serialize_report(report)
