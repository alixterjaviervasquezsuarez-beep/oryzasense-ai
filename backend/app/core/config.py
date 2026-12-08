from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "OryzaSense AI - Agricultura de Precisión"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "postgresql://oryza_admin:oryza_secure_2026@localhost:5432/oryzasense_db"
    SECRET_KEY: str = "cambia_esta_clave_secreta_super_segura_2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    MQTT_BROKER_HOST: str = "mosquitto"
    MQTT_BROKER_PORT: int = 1883

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()