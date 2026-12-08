from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Date,
    ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from app.database.session import Base

# 1. roles
class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(40), unique=True, nullable=False)  # ADMINISTRADOR | AGRICULTOR
    description = Column(String(150))
    users = relationship("User", back_populates="role")

# 2. users
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=False)
    is_active = Column(Boolean, default=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    role = relationship("Role", back_populates="users")
    farmer_profile = relationship("Farmer", back_populates="user", uselist=False)
    activity_logs = relationship("ActivityLog", back_populates="user")

# 3. farmers
class Farmer(Base):
    __tablename__ = "farmers"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    first_name = Column(String(80), nullable=False)
    last_name = Column(String(80), nullable=False)
    document_id = Column(String(20), unique=True, index=True, nullable=False)
    phone = Column(String(25), nullable=False)
    location = Column(String(120), nullable=False)
    address = Column(String(200))
    is_active = Column(Boolean, default=True)
    registered_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="farmer_profile")
    plots = relationship("Plot", back_populates="farmer")
    devices = relationship("Device", back_populates="farmer")
    alerts = relationship("Alert", back_populates="farmer")

# 4. plots (Parcelas de arroz)
class Plot(Base):
    __tablename__ = "plots"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(30), unique=True, index=True, nullable=False)  # ej. PAR-01
    name = Column(String(120), nullable=False)
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=False)
    geographic_location = Column(String(150), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    area_hectares = Column(Float, nullable=False)
    rice_variety = Column(String(80), nullable=False)  # ej. IR-43, Tinajones, Mallares
    sowing_date = Column(Date, nullable=False)
    growth_stage = Column(String(60), nullable=False)  # Germinación, Macollamiento, Floración, Maduración
    crop_status = Column(String(40), default="Óptimo")  # Óptimo, En observación, Alerta fitosanitaria
    notes = Column(Text)

    farmer = relationship("Farmer", back_populates="plots")
    crops = relationship("Crop", back_populates="plot")
    devices = relationship("Device", back_populates="plot")
    inspections = relationship("Inspection", back_populates="plot")
    alerts = relationship("Alert", back_populates="plot")

# 5. crops
class Crop(Base):
    __tablename__ = "crops"
    id = Column(Integer, primary_key=True, index=True)
    plot_id = Column(Integer, ForeignKey("plots.id", ondelete="CASCADE"), nullable=False)
    campaign_name = Column(String(80), nullable=False)
    variety = Column(String(80), nullable=False)
    sowing_date = Column(Date, nullable=False)
    expected_harvest_date = Column(Date)
    current_stage = Column(String(60), nullable=False)
    health_score = Column(Float, default=95.0)
    status = Column(String(40), default="Activo")

    plot = relationship("Plot", back_populates="crops")

# 6. devices
class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(40), unique=True, index=True, nullable=False)  # ej. UAV-RPI5-01, WOKWI-ESP32-04
    name = Column(String(120), nullable=False)
    device_type = Column(String(60), nullable=False)  # Dron experimental, Vehículo terrestre, Raspberry Pi, Cámara, Sensor ambiental
    model = Column(String(80), nullable=False)
    data_origin = Column(String(30), default="WOKWI")  # WOKWI | RASPBERRY_PI
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=True)
    plot_id = Column(Integer, ForeignKey("plots.id"), nullable=True)
    registered_at = Column(DateTime, default=datetime.utcnow)
    last_communication = Column(DateTime, default=datetime.utcnow)
    connection_status = Column(String(20), default="ONLINE")  # ONLINE | OFFLINE
    operational_status = Column(String(30), default="Operativo")  # Operativo | Mantenimiento | Batería baja
    battery_level = Column(Integer, default=100)

    farmer = relationship("Farmer", back_populates="devices")
    plot = relationship("Plot", back_populates="devices")
    sensors = relationship("Sensor", back_populates="device")
    inspections = relationship("Inspection", back_populates="device")

# 7. sensors
class Sensor(Base):
    __tablename__ = "sensors"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    sensor_type = Column(String(60), nullable=False)  # Temperatura, Humedad Amb, Humedad Suelo, Luminosidad, GPS
    unit = Column(String(20), nullable=False)
    is_simulated = Column(Boolean, default=True)
    status = Column(String(20), default="Activo")

    device = relationship("Device", back_populates="sensors")
    readings = relationship("SensorReading", back_populates="sensor")

# 8. sensor_readings
class SensorReading(Base):
    __tablename__ = "sensor_readings"
    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(Integer, ForeignKey("sensors.id", ondelete="CASCADE"), nullable=False)
    air_temperature = Column(Float)
    air_humidity = Column(Float)
    soil_moisture = Column(Float)
    light_intensity = Column(Float)
    battery_level = Column(Integer)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_simulated = Column(Boolean, default=True)
    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)

    sensor = relationship("Sensor", back_populates="readings")

# 9. diseases (Catálogo de enfermedades)
class Disease(Base):
    __tablename__ = "diseases"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    scientific_name = Column(String(120))
    description = Column(Text, nullable=False)
    symptoms = Column(Text, nullable=False)
    reference_image_url = Column(String(255))
    classification = Column(String(60), default="Fúngica")  # Fúngica, Bacteriana, Viral
    recommendations = Column(Text, nullable=False)
    attention_level = Column(String(30), default="Alta")  # Baja, Media, Alta, Crítica

# 10. pests (Catálogo de plagas)
class Pest(Base):
    __tablename__ = "pests"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    scientific_name = Column(String(120))
    description = Column(Text, nullable=False)
    symptoms = Column(Text, nullable=False)
    reference_image_url = Column(String(255))
    classification = Column(String(60), default="Insecto defoliador")
    recommendations = Column(Text, nullable=False)
    attention_level = Column(String(30), default="Media")

# 11. inspections
class Inspection(Base):
    __tablename__ = "inspections"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(40), unique=True, nullable=False)
    plot_id = Column(Integer, ForeignKey("plots.id"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    inspection_type = Column(String(40), default="Vuelo UAV")  # Vuelo UAV, Recorrido UGV, Carga Manual
    status = Column(String(30), default="Completada")
    inspected_at = Column(DateTime, default=datetime.utcnow, index=True)
    notes = Column(Text)

    plot = relationship("Plot", back_populates="inspections")
    device = relationship("Device", back_populates="inspections")
    images = relationship("Image", back_populates="inspection")

# 12. images
class Image(Base):
    __tablename__ = "images"
    id = Column(Integer, primary_key=True, index=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id", ondelete="CASCADE"), nullable=False)
    original_url = Column(String(255), nullable=False)
    processed_url = Column(String(255), nullable=True)
    capture_source = Column(String(40), default="MANUAL")  # MANUAL | UAV_RPI | WOKWI_SIM
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    inspection = relationship("Inspection", back_populates="images")
    diagnoses = relationship("Diagnosis", back_populates="image")

# 13. diagnoses
class Diagnosis(Base):
    __tablename__ = "diagnoses"
    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(Integer, ForeignKey("images.id", ondelete="CASCADE"), nullable=False)
    disease_id = Column(Integer, ForeignKey("diseases.id"), nullable=True)
    pest_id = Column(Integer, ForeignKey("pests.id"), nullable=True)
    detected_label = Column(String(120), nullable=False)
    confidence_score = Column(Float, nullable=False)  # 0.0 - 100.0
    model_architecture = Column(String(60), default="Tiny-YOLOv9 (Demo)")
    is_simulated_ai = Column(Boolean, default=True)
    status = Column(String(30), default="En revisión")  # En revisión | Validado | Pendiente
    observations = Column(Text)
    diagnosed_at = Column(DateTime, default=datetime.utcnow, index=True)

    image = relationship("Image", back_populates="diagnoses")
    disease = relationship("Disease")
    pest = relationship("Pest")

# 14. alerts
class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(60), nullable=False)  # Posible enfermedad, Plaga, Dispositivo desconectado, Batería baja...
    description = Column(Text, nullable=False)
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=True)
    plot_id = Column(Integer, ForeignKey("plots.id"), nullable=True)
    priority = Column(String(20), default="Alta")  # Baja, Media, Alta, Crítica
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    farmer = relationship("Farmer", back_populates="alerts")
    plot = relationship("Plot", back_populates="alerts")

# 15. reports
class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    report_type = Column(String(60), nullable=False)
    format = Column(String(10), nullable=False)  # PDF | XLSX
    generated_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_path = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

# 16. activity_logs
class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    category = Column(String(40), nullable=False)  # IA_DIAGNOSIS | IOT_TELEMETRY | SYSTEM
    event_title = Column(String(160), nullable=False)
    plot_label = Column(String(120))
    device_code = Column(String(50))
    origin_tag = Column(String(40), default="Simulado · Wokwi")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="activity_logs")
    