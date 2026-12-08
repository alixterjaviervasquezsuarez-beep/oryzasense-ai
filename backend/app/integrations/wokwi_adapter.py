from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class NormalizedTelemetry:
    device_uid: str
    source_type: str
    readings: Dict[str, float]
    battery_level: Optional[float] = None
    signal_strength: Optional[int] = None
    raw_payload: Dict[str, Any] = field(default_factory=dict)


SENSOR_KEY_ALIASES: Dict[str, str] = {
    "temp": "TEMPERATURE",
    "temperature": "TEMPERATURE",
    "t": "TEMPERATURE",
    "dht_temp": "TEMPERATURE",
    "hum": "HUMIDITY",
    "humidity": "HUMIDITY",
    "h": "HUMIDITY",
    "dht_hum": "HUMIDITY",
    "soil": "SOIL_MOISTURE",
    "soil_moisture": "SOIL_MOISTURE",
    "moisture": "SOIL_MOISTURE",
    "humedad_suelo": "SOIL_MOISTURE",
    "water": "WATER_LEVEL",
    "water_cm": "WATER_LEVEL",
    "water_level": "WATER_LEVEL",
    "nivel_agua": "WATER_LEVEL",
    "ph": "PH",
    "soil_ph": "PH",
    "ec": "EC",
    "leaf_wetness": "LEAF_WETNESS",
}


class WokwiAdapter:
    """Normalizes heterogeneous telemetry payloads from Wokwi ESP32 simulators and Raspberry Pi edge nodes."""

    @staticmethod
    def infer_source_type(topic: Optional[str], payload: Dict[str, Any]) -> str:
        explicit = str(payload.get("source_type") or payload.get("source") or "").upper()
        if explicit in {"WOKWI", "RASPBERRY_PI", "ESP32"}:
            return explicit

        topic_lower = (topic or "").lower()
        uid_lower = str(payload.get("device_uid") or payload.get("device_id") or "").lower()

        if "wokwi" in topic_lower or "wokwi" in uid_lower:
            return "WOKWI"
        if "rpi" in topic_lower or "raspberry" in topic_lower or "rpi" in uid_lower:
            return "RASPBERRY_PI"
        return "ESP32"

    @classmethod
    def normalize_payload(
        cls,
        payload: Dict[str, Any],
        topic: Optional[str] = None,
    ) -> NormalizedTelemetry:
        device_uid = str(
            payload.get("device_uid")
            or payload.get("device_id")
            or payload.get("uid")
            or (topic.split("/")[-1] if topic else "ESP32-WOKWI-01")
        ).strip()

        source_type = cls.infer_source_type(topic, payload)

        # Support both nested {"sensors": {"temp": 29.1}} and flat {"temp": 29.1, "hum": 82}
        raw_metrics = (
            payload.get("readings")
            if isinstance(payload.get("readings"), dict)
            else payload.get("sensors")
            if isinstance(payload.get("sensors"), dict)
            else payload
        )

        normalized_readings: Dict[str, float] = {}
        for key, value in raw_metrics.items():
            canonical = SENSOR_KEY_ALIASES.get(str(key).lower().strip())
            if canonical and isinstance(value, (int, float)) and not isinstance(value, bool):
                normalized_readings[canonical] = round(float(value), 2)

        battery = payload.get("battery_level", payload.get("battery"))
        signal = payload.get("signal_strength", payload.get("rssi"))

        return NormalizedTelemetry(
            device_uid=device_uid,
            source_type=source_type,
            readings=normalized_readings,
            battery_level=float(battery) if isinstance(battery, (int, float)) else None,
            signal_strength=int(signal) if isinstance(signal, (int, float)) else None,
            raw_payload=payload,
        )
