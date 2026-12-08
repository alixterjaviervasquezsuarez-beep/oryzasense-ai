import math
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.agriculture import Crop, Farmer, Plot
from app.models.catalog import Disease, Pest
from app.models.diagnosis import Diagnosis, Inspection, InspectionImage
from app.models.iot import Device, Sensor, SensorReading
from app.models.system import ActivityLog, Alert
from app.models.user import Role, User


def _generate_demo_leaf_image(
    filename: str,
    lesion_type: str,
    boxes: List[Dict],
) -> Tuple[str, str, str, str, int]:
    """Generate a realistic synthetic rice leaf image + annotated processed image."""
    upload_dir = Path(settings.UPLOAD_DIR)
    orig_dir = upload_dir / "originals"
    proc_dir = upload_dir / "processed"
    samples_dir = upload_dir / "samples"
    orig_dir.mkdir(parents=True, exist_ok=True)
    proc_dir.mkdir(parents=True, exist_ok=True)
    samples_dir.mkdir(parents=True, exist_ok=True)

    width, height = 800, 560
    img = Image.new("RGB", (width, height), (21, 37, 29))
    draw = ImageDraw.Draw(img)

    # Subtle paddy background gradient / bokeh
    rng = random.Random(hash(filename))
    for _ in range(45):
        cx = rng.randint(0, width)
        cy = rng.randint(0, height)
        r = rng.randint(25, 90)
        tone = rng.randint(20, 44)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(tone - 5, tone + 16, tone))

    # Elongated rice leaf blade across canvas
    leaf_points = [
        (70, 390),
        (180, 250),
        (360, 175),
        (560, 145),
        (740, 160),
        (690, 260),
        (510, 320),
        (310, 380),
        (130, 445),
    ]
    draw.polygon(leaf_points, fill=(52, 134, 68), outline=(36, 98, 48))

    # Central midrib vein + parallel rice leaf venation
    draw.line([(95, 412), (380, 275), (725, 178)], fill=(122, 196, 118), width=4)
    for offset in (-26, -14, 14, 26):
        pts = [
            (110, 415 + offset),
            (380, 275 + offset),
            (695, 195 + int(offset * 0.65)),
        ]
        draw.line(pts, fill=(68, 152, 80), width=2)

    # Render pathology lesions matching the diagnosis type
    if lesion_type == "blast":
        # Diamond/spindle necrotic lesions with gray center and dark brown margin
        for box in boxes:
            bx, by, bw, bh = box["x"], box["y"], box["w"], box["h"]
            cx, cy = bx + bw // 2, by + bh // 2
            rx, ry = max(14, bw // 3), max(10, bh // 4)
            draw.ellipse((cx - rx - 6, cy - ry - 4, cx + rx + 6, cy + ry + 4), fill=(214, 168, 52))
            draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(116, 56, 30))
            draw.ellipse((cx - rx // 2, cy - ry // 2, cx + rx // 2, cy + ry // 2), fill=(182, 174, 158))
    elif lesion_type == "brown_spot":
        for box in boxes:
            bx, by, bw, bh = box["x"], box["y"], box["w"], box["h"]
            for i in range(4):
                sx = bx + rng.randint(12, max(16, bw - 14))
                sy = by + rng.randint(12, max(16, bh - 14))
                sr = rng.randint(7, 14)
                draw.ellipse((sx - sr - 3, sy - sr - 3, sx + sr + 3, sy + sr + 3), fill=(218, 184, 68))
                draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(98, 46, 24))
    elif lesion_type == "sheath_blight":
        for box in boxes:
            bx, by, bw, bh = box["x"], box["y"], box["w"], box["h"]
            draw.rounded_rectangle(
                (bx + 10, by + 10, bx + bw - 10, by + bh - 10),
                radius=18,
                fill=(196, 182, 134),
                outline=(108, 62, 34),
                width=4,
            )
    elif lesion_type == "sogata":
        for box in boxes:
            bx, by, bw, bh = box["x"], box["y"], box["w"], box["h"]
            cx, cy = bx + bw // 2, by + bh // 2
            draw.ellipse((cx - 22, cy - 12, cx + 22, cy + 12), fill=(224, 198, 72))
            draw.ellipse((cx - 8, cy - 5, cx + 8, cy + 5), fill=(48, 36, 20))

    orig_path = orig_dir / filename
    sample_path = samples_dir / filename
    img.save(orig_path, format="PNG")
    img.save(sample_path, format="PNG")

    # Draw bounding boxes on processed image
    proc_img = img.copy()
    pdraw = ImageDraw.Draw(proc_img)
    for box in boxes:
        x, y, w, h = box["x"], box["y"], box["w"], box["h"]
        color_hex = box.get("color", "#ef4444")
        pdraw.rectangle((x, y, x + w, y + h), outline=color_hex, width=4)
        label = f"{box['label']} {int(box['confidence'] * 100)}%"
        tag_w = min(width - x, max(160, len(label) * 7 + 16))
        tag_y = max(0, y - 24)
        pdraw.rectangle((x, tag_y, x + tag_w, tag_y + 22), fill=color_hex)
        pdraw.text((x + 6, tag_y + 5), label, fill="#ffffff")

    proc_filename = f"proc_{filename}"
    proc_path = proc_dir / proc_filename
    proc_img.save(proc_path, format="PNG")

    return (
        str(orig_path),
        f"/uploads/originals/{filename}",
        str(proc_path),
        f"/uploads/processed/{proc_filename}",
        orig_path.stat().st_size,
    )


def seed_database(db: Session) -> None:
    """Populate initial demo data idempotently across all 16 OryzaSense AI tables."""
    if db.query(Role).count() > 0:
        return

    now = datetime.now(timezone.utc)

    # 1. Roles
    admin_role = Role(
        name="ADMIN",
        description="Administrador general e ingeniero agrónomo con control completo del sistema",
    )
    farmer_role = Role(
        name="FARMER",
        description="Productor arrocero con acceso a sus parcelas, cultivos, dispositivos y diagnósticos",
    )
    db.add_all([admin_role, farmer_role])
    db.flush()

    # 2. Users
    admin_user = User(
        email="admin@oryzasense.ai",
        hashed_password=hash_password("Admin123!"),
        full_name="Ing. Carlos Mendoza",
        phone="+51 944 120 310",
        is_active=True,
        role_id=admin_role.id,
        last_login=now - timedelta(hours=2),
    )
    farmer1_user = User(
        email="farmer@oryzasense.ai",
        hashed_password=hash_password("Farmer123!"),
        full_name="Juan Carlos Quispe",
        phone="+51 979 445 210",
        is_active=True,
        role_id=farmer_role.id,
        last_login=now - timedelta(hours=5),
    )
    farmer2_user = User(
        email="maria.lopez@oryzasense.ai",
        hashed_password=hash_password("Farmer123!"),
        full_name="María Elena López",
        phone="+51 948 312 880",
        is_active=True,
        role_id=farmer_role.id,
        last_login=now - timedelta(days=1),
    )
    farmer3_user = User(
        email="pedro.ramirez@oryzasense.ai",
        hashed_password=hash_password("Farmer123!"),
        full_name="Pedro Ramírez Castillo",
        phone="+51 968 205 119",
        is_active=True,
        role_id=farmer_role.id,
    )
    db.add_all([admin_user, farmer1_user, farmer2_user, farmer3_user])
    db.flush()

    # 3. Farmers
    farmer1 = Farmer(
        user_id=farmer1_user.id,
        document_id="41829301",
        farm_name="Fundo El Dorado",
        region="Lambayeque",
        province="Chiclayo",
        district="Ferreñafe",
        address="Carretera Ferreñafe Km 8.5, Sector Mochumí",
        experience_years=14,
    )
    farmer2 = Farmer(
        user_id=farmer2_user.id,
        document_id="45201948",
        farm_name="Cooperativa Valle Jequetepeque",
        region="La Libertad",
        province="Pacasmayo",
        district="Guadalupe",
        address="Valle Jequetepeque Lote 14, Sector Limoncarro",
        experience_years=9,
    )
    farmer3 = Farmer(
        user_id=farmer3_user.id,
        document_id="40912834",
        farm_name="Agrícola San Martín",
        region="Piura",
        province="Piura",
        district="Tambogrande",
        address="Margen Izquierda Canal Biaggio Arbulú Km 4",
        experience_years=18,
    )
    db.add_all([farmer1, farmer2, farmer3])
    db.flush()

    # 4. Plots (6 numbered plots with realistic Peru rice belt coordinates)
    plots_data = [
        {
            "farmer_id": farmer1.id,
            "code": "P-01",
            "name": "Parcela Norte - El Dorado",
            "area_hectares": 12.5,
            "latitude": -6.6425,
            "longitude": -79.7912,
            "soil_type": "Franco Arcilloso",
            "irrigation_type": "Inundación controlada (Poza)",
            "status": "CRITICAL",
        },
        {
            "farmer_id": farmer1.id,
            "code": "P-02",
            "name": "Parcela Sur - Poza Principal",
            "area_hectares": 9.8,
            "latitude": -6.6490,
            "longitude": -79.7845,
            "soil_type": "Arcilloso Aluvial",
            "irrigation_type": "Inundación controlada (Poza)",
            "status": "OPTIMAL",
        },
        {
            "farmer_id": farmer1.id,
            "code": "P-03",
            "name": "Lote Experimental INIA",
            "area_hectares": 6.4,
            "latitude": -6.6382,
            "longitude": -79.7980,
            "soil_type": "Franco Limoso",
            "irrigation_type": "Riego intermitente (AWD)",
            "status": "WARNING",
        },
        {
            "farmer_id": farmer2.id,
            "code": "P-04",
            "name": "Sector Guadalupe Alta",
            "area_hectares": 15.2,
            "latitude": -7.2465,
            "longitude": -79.4712,
            "soil_type": "Franco Arcilloso",
            "irrigation_type": "Inundación controlada (Poza)",
            "status": "OPTIMAL",
        },
        {
            "farmer_id": farmer2.id,
            "code": "P-05",
            "name": "Sector Limoncarro Bajo",
            "area_hectares": 11.0,
            "latitude": -7.2598,
            "longitude": -79.4834,
            "soil_type": "Arcilloso",
            "irrigation_type": "Riego por gravedad",
            "status": "WARNING",
        },
        {
            "farmer_id": farmer3.id,
            "code": "P-06",
            "name": "Valle Piura - Parcela San Martín",
            "area_hectares": 18.7,
            "latitude": -5.1892,
            "longitude": -80.4210,
            "soil_type": "Franco Arenoso Arcilloso",
            "irrigation_type": "Inundación controlada (Poza)",
            "status": "OPTIMAL",
        },
    ]

    plots: List[Plot] = []
    for item in plots_data:
        lat, lon = item["latitude"], item["longitude"]
        delta = 0.0024
        item["polygon_geojson"] = {
            "type": "Polygon",
            "coordinates": [
                [
                    [lon - delta, lat - delta],
                    [lon + delta, lat - delta],
                    [lon + delta, lat + delta],
                    [lon - delta, lat + delta],
                    [lon - delta, lat - delta],
                ]
            ],
        }
        plot = Plot(**item)
        db.add(plot)
        plots.append(plot)
    db.flush()

    # 5. Crops
    today = date.today()
    crops_data = [
        (plots[0].id, "INIA 509 - La Esperanza", "PANICLE_INITIATION", 65, 9.2, 68.5, "AT_RISK"),
        (plots[1].id, "IR-64 Mejorado", "TILLERING", 42, 8.8, 96.2, "ACTIVE"),
        (plots[2].id, "Tinajones", "FLOWERING", 82, 8.1, 82.0, "AT_RISK"),
        (plots[3].id, "Mallares", "TILLERING", 38, 9.4, 95.0, "ACTIVE"),
        (plots[4].id, "INIA 509 - La Esperanza", "VEGETATIVE", 25, 8.6, 84.5, "ACTIVE"),
        (plots[5].id, "NIR II", "MATURATION", 104, 9.8, 94.0, "ACTIVE"),
    ]
    crops: List[Crop] = []
    for plot_id, variety, stage, days_ago, yld, score, st in crops_data:
        crop = Crop(
            plot_id=plot_id,
            variety=variety,
            phenological_stage=stage,
            sowing_date=today - timedelta(days=days_ago),
            expected_harvest_date=today + timedelta(days=max(15, 130 - days_ago)),
            estimated_yield_tons=yld,
            health_score=score,
            status=st,
        )
        db.add(crop)
        crops.append(crop)
    db.flush()

    # 6. Devices & 7. Sensors
    devices_spec = [
        (
            plots[0].id,
            "ESP32-WOKWI-01",
            "Nodo Simulado Wokwi #01 (El Dorado Norte)",
            "WOKWI",
            "v2.1.0-wokwi",
            "10.42.0.101",
            "oryzasense/telemetry/wokwi/ESP32-WOKWI-01",
            "ONLINE",
            98.0,
            -54,
        ),
        (
            plots[1].id,
            "RPI-EDGE-01",
            "Gateway Raspberry Pi 4 #01 (Poza Principal)",
            "RASPBERRY_PI",
            "v3.0.4-rpi",
            "192.168.10.24",
            "oryzasense/telemetry/rpi/RPI-EDGE-01",
            "ONLINE",
            100.0,
            -48,
        ),
        (
            plots[2].id,
            "ESP32-WOKWI-02",
            "Nodo Simulado Wokwi #02 (Lote INIA)",
            "WOKWI",
            "v2.1.0-wokwi",
            "10.42.0.102",
            "oryzasense/telemetry/wokwi/ESP32-WOKWI-02",
            "ONLINE",
            92.0,
            -61,
        ),
        (
            plots[3].id,
            "RPI-EDGE-02",
            "Gateway Raspberry Pi 4 #02 (Guadalupe)",
            "RASPBERRY_PI",
            "v3.0.4-rpi",
            "192.168.12.18",
            "oryzasense/telemetry/rpi/RPI-EDGE-02",
            "ONLINE",
            100.0,
            -52,
        ),
        (
            plots[4].id,
            "ESP32-FIELD-05",
            "Estación Solar ESP32 #05 (Limoncarro)",
            "ESP32",
            "v1.8.2",
            "172.16.4.55",
            "oryzasense/telemetry/esp32/ESP32-FIELD-05",
            "ONLINE",
            76.5,
            -71,
        ),
        (
            plots[5].id,
            "RPI-EDGE-03",
            "Gateway Raspberry Pi 4 #03 (Piura)",
            "RASPBERRY_PI",
            "v3.0.4-rpi",
            "192.168.20.11",
            "oryzasense/telemetry/rpi/RPI-EDGE-03",
            "OFFLINE",
            18.0,
            -88,
        ),
    ]

    devices: List[Device] = []
    sensor_templates = [
        ("TEMPERATURE", "°C", 18.0, 34.0),
        ("HUMIDITY", "%", 50.0, 88.0),
        ("SOIL_MOISTURE", "%", 55.0, 95.0),
        ("WATER_LEVEL", "cm", 3.0, 15.0),
        ("PH", "pH", 5.5, 7.2),
    ]
    all_sensors: List[Tuple[Device, Sensor]] = []

    for idx, spec in enumerate(devices_spec):
        dev = Device(
            plot_id=spec[0],
            device_uid=spec[1],
            name=spec[2],
            source_type=spec[3],
            firmware_version=spec[4],
            ip_address=spec[5],
            mqtt_topic=spec[6],
            status=spec[7],
            battery_level=spec[8],
            signal_strength=spec[9],
            last_seen=now - timedelta(minutes=2 if spec[7] == "ONLINE" else 240),
        )
        db.add(dev)
        db.flush()
        devices.append(dev)

        for stype, unit, smin, smax in sensor_templates:
            sensor = Sensor(
                device_id=dev.id,
                sensor_code=f"{dev.device_uid}-{stype[:4]}",
                sensor_type=stype,
                unit=unit,
                min_threshold=smin,
                max_threshold=smax,
                is_active=True,
            )
            db.add(sensor)
            db.flush()
            all_sensors.append((dev, sensor))

    # 8. Historical Sensor Readings (last 24 hours, every 2 hours)
    for dev, sensor in all_sensors:
        for h in range(12, -1, -1):
            ts = now - timedelta(hours=h * 2)
            phase = (12 - h) * 0.5 + dev.id
            if sensor.sensor_type == "TEMPERATURE":
                base = 27.5 + 3.2 * math.sin(phase)
                if dev.plot_id == plots[0].id and h == 0:
                    base = 35.4  # Slight high temp trigger on Plot 1
            elif sensor.sensor_type == "HUMIDITY":
                base = 79.0 + 7.5 * math.cos(phase)
                if dev.plot_id == plots[0].id and h == 0:
                    base = 92.8  # High humidity favorable for Pyricularia
            elif sensor.sensor_type == "SOIL_MOISTURE":
                base = 76.0 + 5.0 * math.sin(phase * 0.7)
            elif sensor.sensor_type == "WATER_LEVEL":
                base = 7.8 + 1.6 * math.cos(phase * 0.8)
                if dev.plot_id == plots[4].id and h == 0:
                    base = 2.1  # Low water alert on Plot 5
            else:  # PH
                base = 6.3 + 0.25 * math.sin(phase)

            val = round(base, 2)
            flag = "VALID"
            if (sensor.min_threshold is not None and val < sensor.min_threshold) or (
                sensor.max_threshold is not None and val > sensor.max_threshold
            ):
                flag = "OUT_OF_RANGE"

            db.add(
                SensorReading(
                    sensor_id=sensor.id,
                    device_id=dev.id,
                    plot_id=dev.plot_id,
                    source_type=dev.source_type,
                    value=val,
                    unit=sensor.unit,
                    quality_flag=flag,
                    raw_payload={"device_uid": dev.device_uid, sensor.sensor_type.lower(): val},
                    recorded_at=ts,
                )
            )

    # 9. Catalog: Diseases
    diseases_data = [
        Disease(
            code="PYR-01",
            common_name="Añublo del Arroz (Quemazón)",
            scientific_name="Pyricularia oryzae (Magnaporthe oryzae)",
            pathogen_type="FUNGUS",
            severity_level="CRITICAL",
            symptoms="Lesiones en forma de diamante o huso con centro grisáceo y bordes marrón rojizo; puede afectar cuello de panícula.",
            favorable_conditions="Humedad relativa > 88%, temperaturas entre 24-28 °C, rocío prolongado y exceso de fertilización nitrogenada.",
            recommended_treatment="Aplicar Triciclazol 75% WP (0.6 kg/ha) o Azoxistrobina + Difenoconazol; drenar temporalmente si hay exceso de nitrógeno.",
            prevention_measures="Usar variedades tolerantes (INIA 509), fraccionar el nitrógeno y mantener densidad de siembra adecuada.",
        ),
        Disease(
            code="RHI-02",
            common_name="Tizón de la Vaina",
            scientific_name="Rhizoctonia solani",
            pathogen_type="FUNGUS",
            severity_level="HIGH",
            symptoms="Manchas elipsoidales verdosas a blanco-grisáceas con borde marrón oscuro cerca de la línea de agua en las vainas foliares.",
            favorable_conditions="Alta densidad de macollamiento, temperaturas 28-32 °C y humedad superior al 85%.",
            recommended_treatment="Aplicar Validamicina o Flutolanil dirigido a la base del tallo en etapas tempranas de infección.",
            prevention_measures="Evitar siembras excesivamente densas, eliminar malezas hospederas y manejar balanceadamente N-K.",
        ),
        Disease(
            code="BIP-03",
            common_name="Mancha Parda (Helmintosporiosis)",
            scientific_name="Bipolaris oryzae",
            pathogen_type="FUNGUS",
            severity_level="MODERATE",
            symptoms="Múltiples manchas circulares u ovaladas color marrón chocolate con halo amarillento distribuidas en la lámina foliar.",
            favorable_conditions="Suelos deficientes en potasio o silicio, estrés hídrico y temperaturas cálidas.",
            recommended_treatment="Corregir nutrición foliar con potasio y silicio; en severidad alta aplicar Propiconazol o Mancozeb.",
            prevention_measures="Tratamiento de semilla certificada y fertilización balanceada con K2O y Si.",
        ),
        Disease(
            code="XAN-04",
            common_name="Tizón Bacteriano de la Hoja",
            scientific_name="Xanthomonas oryzae pv. oryzae",
            pathogen_type="BACTERIA",
            severity_level="CRITICAL",
            symptoms="Estrías acuosas verde-amarillentas desde los bordes hacia la nervadura central que se secan formando necrosis pajiza.",
            favorable_conditions="Lluvias intensas con viento, heridas mecánicas y lámina de agua estancada contaminada.",
            recommended_treatment="Aplicar bactericidas cúpricos o kasugamicina de forma localizada; evitar paso de maquinaria en parcelas húmedas.",
            prevention_measures="Desinfección de herramientas, control de drenaje y uso de cultivares resistentes.",
        ),
        Disease(
            code="HBV-05",
            common_name="Virus de la Hoja Blanca",
            scientific_name="Rice Hoja Blanca Virus (RHBV)",
            pathogen_type="VIRUS",
            severity_level="HIGH",
            symptoms="Bandas cloróticas blanquecinas paralelas a las nervaduras y enrollamiento foliar; reducción severa del llenado de grano.",
            favorable_conditions="Alta población del insecto vector Tagosodes orizicolus durante fases vegetativas.",
            recommended_treatment="Sin control curativo viral; enfocar manejo inmediato en el control del vector Sogata y erradicación de focos.",
            prevention_measures="Monitoreo continuo con trampas para Tagosodes y siembra sincrónica regional.",
        ),
    ]
    db.add_all(diseases_data)
    db.flush()

    # 10. Catalog: Pests
    pests_data = [
        Pest(
            code="TAG-01",
            common_name="Sogata del Arroz",
            scientific_name="Tagosodes orizicolus",
            pest_type="INSECT",
            damage_stage="Macollamiento y Pre-floración",
            severity_level="CRITICAL",
            symptoms="Succión de savia que produce amarillamiento ('quemazón por tolva'), presencia de fumagina y transmisión del Virus de la Hoja Blanca.",
            biological_control="Conservación de arañas depredadoras, chinches miridos y parasitoides de huevos (Anagrus spp.).",
            chemical_control="Aplicar Imidacloprid o Thiamethoxam solo al superar el umbral de acción.",
            monitoring_threshold="Más de 5 individuos por golpe de red entomológica o 2 ninfas por macollo.",
        ),
        Pest(
            code="HYD-02",
            common_name="Mosca Minadora del Arroz",
            scientific_name="Hydrellia wirthi",
            pest_type="INSECT",
            damage_stage="Plántula e Inicio de Macollamiento",
            severity_level="MODERATE",
            symptoms="Galerías o minas translúcidas y bordes rasgados en hojas jóvenes flotantes.",
            biological_control="Parasitoides bracónidos (Opius spp.) y drenaje superficial temporal.",
            chemical_control="Spinosad o Clorantraniliprol si supera el 20% de hojas dañadas en plántula.",
            monitoring_threshold="Más de 15-20% de plántulas con minas activas antes de los 30 días.",
        ),
        Pest(
            code="RUP-03",
            common_name="Barrenador del Tallo (Novia del Arroz)",
            scientific_name="Rupela albinella",
            pest_type="INSECT",
            damage_stage="Macollamiento a Floración",
            severity_level="HIGH",
            symptoms="Corazón muerto en etapa vegetativa y panículas blancas vacías en etapa reproductiva.",
            biological_control="Liberación de Trichogramma spp. y preservación de Telenomus spp.",
            chemical_control="Clorantraniliprol granulado o foliar al detectar picos de postura.",
            monitoring_threshold="Más de 2 masas de huevos por m² o 5% de macollos con corazón muerto.",
        ),
        Pest(
            code="POM-04",
            common_name="Caracol Manzana Dorado",
            scientific_name="Pomacea canaliculata",
            pest_type="MOLLUSK",
            damage_stage="Trasplante y Emergencia",
            severity_level="HIGH",
            symptoms="Corte limpio de plántulas tiernas a nivel del agua y parches despoblados en las pozas.",
            biological_control="Recolección manual, colocación de mallas en compuertas y patos en rastrojo.",
            chemical_control="Cebos de niclosamida o saponina vegetal focalizada en zonas bajas.",
            monitoring_threshold="Más de 1 caracol por m² durante los primeros 25 días tras el trasplante.",
        ),
    ]
    db.add_all(pests_data)
    db.flush()

    # 11. Inspections, 12. Images, 13. Diagnoses (seed 5 realistic visual inspections)
    seed_inspections = [
        {
            "code": "INSP-2026-001",
            "plot": plots[0],
            "crop": crops[0],
            "user": farmer1_user,
            "source": "RASPBERRY_CAM",
            "days_ago": 3,
            "lesion_type": "blast",
            "filename": "sample_pyricularia_01.png",
            "disease": diseases_data[0],
            "pest": None,
            "label": "Añublo del Arroz (Pyricularia oryzae)",
            "category": "DISEASE",
            "confidence": 0.94,
            "severity": "CRITICAL",
            "affected": 28.4,
            "boxes": [
                {"x": 195, "y": 215, "w": 150, "h": 95, "label": "Pyricularia oryzae", "confidence": 0.94, "color": "#ef4444"},
                {"x": 410, "y": 170, "w": 135, "h": 85, "label": "Pyricularia oryzae", "confidence": 0.89, "color": "#ef4444"},
            ],
            "notes": "Lesiones fusiformes detectadas en tercio superior de poza norte.",
            "recommendations": diseases_data[0].recommended_treatment,
        },
        {
            "code": "INSP-2026-002",
            "plot": plots[1],
            "crop": crops[1],
            "user": farmer1_user,
            "source": "UPLOAD",
            "days_ago": 2,
            "lesion_type": "healthy",
            "filename": "sample_healthy_02.png",
            "disease": None,
            "pest": None,
            "label": "Hoja Sana (Sin Patologías)",
            "category": "HEALTHY",
            "confidence": 0.97,
            "severity": "NONE",
            "affected": 0.0,
            "boxes": [
                {"x": 150, "y": 180, "w": 460, "h": 210, "label": "Tejido Foliar Sano", "confidence": 0.97, "color": "#10b981"},
            ],
            "notes": "Control rutinario de macollamiento en Poza Principal.",
            "recommendations": "Cultivo en estado fitosanitario óptimo. Mantener lámina de agua entre 5 y 8 cm.",
        },
        {
            "code": "INSP-2026-003",
            "plot": plots[2],
            "crop": crops[2],
            "user": admin_user,
            "source": "DRONE",
            "days_ago": 1,
            "lesion_type": "brown_spot",
            "filename": "sample_bipolaris_03.png",
            "disease": diseases_data[2],
            "pest": None,
            "label": "Mancha Parda (Bipolaris oryzae)",
            "category": "DISEASE",
            "confidence": 0.88,
            "severity": "MODERATE",
            "affected": 14.2,
            "boxes": [
                {"x": 240, "y": 210, "w": 160, "h": 110, "label": "Bipolaris oryzae", "confidence": 0.88, "color": "#f59e0b"},
            ],
            "notes": "Manchas necróticas dispersas en hojas bajeras del lote experimental.",
            "recommendations": diseases_data[2].recommended_treatment,
        },
        {
            "code": "INSP-2026-004",
            "plot": plots[4],
            "crop": crops[4],
            "user": farmer2_user,
            "source": "UPLOAD",
            "days_ago": 1,
            "lesion_type": "sheath_blight",
            "filename": "sample_rhizoctonia_04.png",
            "disease": diseases_data[1],
            "pest": None,
            "label": "Tizón de la Vaina (Rhizoctonia solani)",
            "category": "DISEASE",
            "confidence": 0.91,
            "severity": "HIGH",
            "affected": 21.0,
            "boxes": [
                {"x": 280, "y": 195, "w": 185, "h": 115, "label": "Rhizoctonia solani", "confidence": 0.91, "color": "#f97316"},
            ],
            "notes": "Inspección de vaina foliar tras lluvias cálidas.",
            "recommendations": diseases_data[1].recommended_treatment,
        },
        {
            "code": "INSP-2026-005",
            "plot": plots[3],
            "crop": crops[3],
            "user": farmer2_user,
            "source": "DEMO",
            "days_ago": 0,
            "lesion_type": "sogata",
            "filename": "sample_sogata_05.png",
            "disease": None,
            "pest": pests_data[0],
            "label": "Sogata del Arroz (Tagosodes orizicolus)",
            "category": "PEST",
            "confidence": 0.86,
            "severity": "HIGH",
            "affected": 11.5,
            "boxes": [
                {"x": 355, "y": 205, "w": 110, "h": 80, "label": "Tagosodes orizicolus", "confidence": 0.86, "color": "#ef4444"},
            ],
            "notes": "Presencia de ninfas en el envés de hojas centrales.",
            "recommendations": f"{pests_data[0].biological_control} {pests_data[0].chemical_control}",
        },
    ]

    created_diagnoses: List[Diagnosis] = []
    for item in seed_inspections:
        orig_p, orig_u, proc_p, proc_u, size_b = _generate_demo_leaf_image(
            item["filename"], item["lesion_type"], item["boxes"]
        )
        ts = now - timedelta(days=item["days_ago"], hours=3)
        insp = Inspection(
            plot_id=item["plot"].id,
            crop_id=item["crop"].id,
            requested_by_user_id=item["user"].id,
            inspection_code=item["code"],
            capture_source=item["source"],
            notes=item["notes"],
            status="COMPLETED",
            inspected_at=ts,
        )
        db.add(insp)
        db.flush()

        img = InspectionImage(
            inspection_id=insp.id,
            original_path=orig_p,
            original_url=orig_u,
            processed_path=proc_p,
            processed_url=proc_u,
            width=800,
            height=560,
            file_size_bytes=size_b,
            mime_type="image/png",
            uploaded_at=ts,
        )
        db.add(img)
        db.flush()

        diag = Diagnosis(
            inspection_id=insp.id,
            image_id=img.id,
            disease_id=item["disease"].id if item["disease"] else None,
            pest_id=item["pest"].id if item["pest"] else None,
            detected_label=item["label"],
            category=item["category"],
            confidence=item["confidence"],
            severity=item["severity"],
            affected_area_pct=item["affected"],
            bounding_boxes=item["boxes"],
            ai_engine_mode="demo",
            model_version="oryzasense-demo-v1",
            recommendations=item["recommendations"],
            diagnosed_at=ts,
        )
        db.add(diag)
        db.flush()
        created_diagnoses.append(diag)

    # 14. Alerts
    alerts_data = [
        Alert(
            plot_id=plots[0].id,
            device_id=devices[0].id,
            alert_type="SENSOR_THRESHOLD",
            severity="CRITICAL",
            title="Humedad crítica (92.8%) y temperatura elevada en Parcela Norte",
            message="El nodo ESP32-WOKWI-01 reportó humedad relativa del 92.8% (>88%) y 35.4 °C. Riesgo alto de brote de Pyricularia oryzae.",
            source_type="WOKWI",
            is_read=False,
            is_resolved=False,
            created_at=now - timedelta(minutes=25),
        ),
        Alert(
            plot_id=plots[0].id,
            diagnosis_id=created_diagnoses[0].id,
            alert_type="DISEASE_DETECTED",
            severity="CRITICAL",
            title="Detección IA: Añublo del Arroz (94% confianza)",
            message="Inspección INSP-2026-001 identificó lesiones activas de Pyricularia oryzae cubriendo 28.4% del área foliar analizada.",
            source_type="AI_ENGINE",
            is_read=False,
            is_resolved=False,
            created_at=now - timedelta(hours=4),
        ),
        Alert(
            plot_id=plots[4].id,
            device_id=devices[4].id,
            alert_type="SENSOR_THRESHOLD",
            severity="WARNING",
            title="Lámina de agua baja (2.1 cm) en Sector Limoncarro",
            message="Nivel de agua por debajo del mínimo configurado (3.0 cm). Se recomienda programar reposición de riego.",
            source_type="RASPBERRY_PI",
            is_read=False,
            is_resolved=False,
            created_at=now - timedelta(hours=1),
        ),
        Alert(
            plot_id=plots[5].id,
            device_id=devices[5].id,
            alert_type="DEVICE_OFFLINE",
            severity="HIGH",
            title="Gateway RPI-EDGE-03 sin conexión (4h)",
            message="El nodo Raspberry Pi en Parcela San Martín no envía telemetría MQTT desde hace 4 horas y reportó batería al 18%.",
            source_type="RASPBERRY_PI",
            is_read=True,
            is_resolved=False,
            created_at=now - timedelta(hours=3),
        ),
        Alert(
            plot_id=plots[3].id,
            diagnosis_id=created_diagnoses[4].id,
            alert_type="PEST_DETECTED",
            severity="HIGH",
            title="Plaga detectada: Sogata del Arroz (Tagosodes orizicolus)",
            message="Detección visual con 86% de confianza en Sector Guadalupe Alta. Monitorear umbral con red entomológica.",
            source_type="AI_ENGINE",
            is_read=True,
            is_resolved=True,
            resolved_by_user_id=admin_user.id,
            resolved_at=now - timedelta(minutes=45),
            created_at=now - timedelta(hours=8),
        ),
    ]
    db.add_all(alerts_data)

    # 15. Activity Logs
    logs_data = [
        ActivityLog(
            user_id=admin_user.id,
            action="SYSTEM_SEED",
            entity_type="SYSTEM",
            entity_id="init",
            details={"message": "Inicialización de datos demostrativos OryzaSense AI"},
            ip_address="127.0.0.1",
            created_at=now - timedelta(days=3),
        ),
        ActivityLog(
            user_id=farmer1_user.id,
            action="RUN_DIAGNOSIS",
            entity_type="DIAGNOSIS",
            entity_id=str(created_diagnoses[0].id),
            details={"inspection_code": "INSP-2026-001", "detected_label": "Pyricularia oryzae"},
            ip_address="190.232.14.22",
            created_at=now - timedelta(hours=4),
        ),
        ActivityLog(
            user_id=admin_user.id,
            action="RESOLVE_ALERT",
            entity_type="ALERT",
            entity_id="5",
            details={"title": "Plaga detectada: Sogata del Arroz"},
            ip_address="190.232.10.5",
            created_at=now - timedelta(minutes=45),
        ),
    ]
    db.add_all(logs_data)
    db.commit()
