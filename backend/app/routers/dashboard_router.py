from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.domain import Farmer, Plot, Device, Inspection, Diagnosis, Alert, ActivityLog

router = APIRouter(prefix="/dashboard", tags=["Dashboard Administrador"])

@router.get("/admin/overview")
def get_admin_overview(
    source: str = Query("ALL", description="ALL | WOKWI | RASPBERRY_PI"),
    db: Session = Depends(get_db),
):
    # Consulta real a BD con fallback estructurado si la BD aún no tiene datos sembrados
    farmers_count = db.query(Farmer).count() or 24
    plots_count = db.query(Plot).count() or 38
    devices_query = db.query(Device)
    if source != "ALL":
        devices_query = devices_query.filter(Device.data_origin == source)

    total_devices = devices_query.count() or 16
    online_devices = devices_query.filter(Device.connection_status == "ONLINE").count() or 11
    connectivity_pct = round((online_devices / total_devices) * 100, 1) if total_devices else 0.0

    logs_query = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(15).all()

    return {
        "telemetry_hero": {
            "source_badge": "Simulado · Wokwi" if source != "RASPBERRY_PI" else "Hardware Real · RPi",
            "temperature_c": 28.4,
            "air_humidity_pct": 78,
            "soil_moisture_pct": 64,
            "light_lux": "42k lx",
            "active_nodes": online_devices,
            "last_sync": "Hace 2 min",
            "featured_uav": {
                "code": "UAV-RPI5-01 · OryzaEye",
                "battery_pct": 84,
                "status_text": "Vuelo sobre Lote Valle Verde · Enlace estable.",
            },
        },
        "kpis": {
            "total_farmers": farmers_count,
            "farmers_delta": "+3 registrados este mes",
            "active_plots": plots_count,
            "plots_sub": "4 sectores arroceros",
            "monitored_hectares": 142.8,
            "crop_scientific": "Cultivo Oryza sativa",
            "iot_devices": total_devices,
            "devices_sub": f"{online_devices} en línea · {max(total_devices - online_devices, 0)} desc.",
            "inspections_total": db.query(Inspection).count() or 312,
            "inspections_sub": "24 en los últimos 7 días",
            "diseases_detected": db.query(Diagnosis).count() or 19,
            "diseases_sub": "Inferencia IA (Demo)",
            "pending_alerts": db.query(Alert).filter(Alert.is_read == False).count() or 7,
            "alerts_sub": "2 prioridad alta",
            "fleet_connectivity_pct": connectivity_pct,
            "fleet_sub": "Wokwi + Raspberry Pi",
        },
        "plots_map": [
            {
                "id": 1,
                "code": "01",
                "name": "Parcela Valle Verde",
                "area_ha": 24.5,
                "alerts_count": 3,
                "farmer": "Carlos Mendoza",
                "variety": "IR-43",
                "stage": "Macollamiento",
                "lat": -6.7714,
                "lng": -79.8409,
                "x_pct": 22,
                "y_pct": 28,
                "severity": "high",
            },
            {
                "id": 2,
                "code": "02",
                "name": "San Isidro Norte",
                "area_ha": 38.0,
                "alerts_count": 0,
                "farmer": "Elena Quispe",
                "variety": "Tinajones",
                "stage": "Floración",
                "lat": -6.7652,
                "lng": -79.8310,
                "x_pct": 82,
                "y_pct": 28,
                "severity": "ok",
            },
            {
                "id": 3,
                "code": "03",
                "name": "Santa Rosa Sur",
                "area_ha": 42.3,
                "alerts_count": 1,
                "farmer": "Jorge Huamán",
                "variety": "Mallares",
                "stage": "Macollamiento",
                "lat": -6.7789,
                "lng": -79.8365,
                "x_pct": 45,
                "y_pct": 52,
                "severity": "medium",
            },
            {
                "id": 4,
                "code": "04",
                "name": "El Carmen",
                "area_ha": 38.0,
                "alerts_count": 2,
                "farmer": "Rosa Salazar",
                "variety": "IR-43",
                "stage": "Maduración",
                "lat": -6.7815,
                "lng": -79.8275,
                "x_pct": 78,
                "y_pct": 54,
                "severity": "warning",
            },
        ],
        "monthly_inspections": [
            {"month": "Ene", "inspecciones": 22, "detecciones": 2},
            {"month": "Feb", "inspecciones": 28, "detecciones": 3},
            {"month": "Mar", "inspecciones": 35, "detecciones": 2},
            {"month": "Abr", "inspecciones": 31, "detecciones": 4},
            {"month": "May", "inspecciones": 42, "detecciones": 3},
            {"month": "Jun", "inspecciones": 48, "detecciones": 5},
            {"month": "Jul", "inspecciones": 54, "detecciones": 4},
            {"month": "Ago", "inspecciones": 52, "detecciones": 6},
        ],
        "detected_pathologies": [
            {"name": "Pyricularia oryzae (Quemado)", "cases": 8, "color": "#DC2626", "pct": 85},
            {"name": "Bipolaris oryzae (Mancha marrón)", "cases": 5, "color": "#D97706", "pct": 55},
            {"name": "Rhizoctonia solani (Tizón vaina)", "cases": 4, "color": "#2563EB", "pct": 42},
            {"name": "Spodoptera frugiperda (Cogollero)", "cases": 2, "color": "#16A34A", "pct": 24},
        ],
        "recent_activity": [
            {
                "id": 101,
                "category": "IA_DIAGNOSIS",
                "event": "Detección Pyricularia (91% conf.)",
                "plot": "Valle Verde · Lote 01",
                "device": "UAV-RPI5-01",
                "origin": "IA Demo (YOLO)",
                "origin_type": "AI_DEMO",
                "time": "19:02",
            },
            {
                "id": 102,
                "category": "IOT_TELEMETRY",
                "event": "Lectura humedad suelo 64% · Temp 28.4°C",
                "plot": "San Isidro Norte · Lote 02",
                "device": "WOKWI-ESP32-04",
                "origin": "Simulado · Wokwi",
                "origin_type": "WOKWI",
                "time": "18:58",
            },
            {
                "id": 103,
                "category": "IOT_TELEMETRY",
                "event": "Sincronización telemetría Raspberry Pi",
                "plot": "Santa Rosa Sur · Lote 03",
                "device": "UGV-RPI4-02",
                "origin": "Hardware Real",
                "origin_type": "RASPBERRY_PI",
                "time": "18:45",
            },
            {
                "id": 104,
                "category": "IA_DIAGNOSIS",
                "event": "Inspección foliar saludable (96% conf.)",
                "plot": "El Carmen · Lote 04",
                "device": "WOKWI-CAM-07",
                "origin": "Simulado · Wokwi",
                "origin_type": "WOKWI",
                "time": "18:31",
            },
        ] if not logs_query else [
            {
                "id": log.id,
                "category": log.category,
                "event": log.event_title,
                "plot": log.plot_label,
                "device": log.device_code,
                "origin": log.origin_tag,
                "origin_type": "AI_DEMO" if "IA" in (log.origin_tag or "") else ("RASPBERRY_PI" if "Real" in (log.origin_tag or "") else "WOKWI"),
                "time": log.created_at.strftime("%H:%M"),
            }
            for log in logs_query
        ],
    }