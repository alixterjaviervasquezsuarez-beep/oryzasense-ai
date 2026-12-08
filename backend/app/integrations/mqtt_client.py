import asyncio
import json
import logging
from typing import Optional

import paho.mqtt.client as mqtt

from app.core.config import settings
from app.database.session import SessionLocal
from app.integrations.wokwi_adapter import WokwiAdapter
from app.services.iot_service import IoTService

logger = logging.getLogger("oryzasense.mqtt")


class MQTTTelemetrySubscriber:
    """Background Mosquitto MQTT subscriber for Wokwi ESP32 and Raspberry Pi telemetry."""

    def __init__(self) -> None:
        self._client: Optional[mqtt.Client] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._running = False

    def start(self, loop: asyncio.AbstractEventLoop) -> None:
        if not settings.MQTT_ENABLED:
            logger.info("MQTT subscriber disabled via configuration.")
            return

        self._loop = loop
        try:
            client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=settings.MQTT_CLIENT_ID,
            )
            client.on_connect = self._on_connect
            client.on_message = self._on_message
            client.on_disconnect = self._on_disconnect

            client.connect_async(
                settings.MQTT_BROKER_HOST,
                settings.MQTT_BROKER_PORT,
                keepalive=60,
            )
            client.loop_start()
            self._client = client
            self._running = True
            logger.info(
                "MQTT subscriber started for %s:%s (%s)",
                settings.MQTT_BROKER_HOST,
                settings.MQTT_BROKER_PORT,
                settings.MQTT_TOPIC_PREFIX,
            )
        except Exception as exc:
            logger.warning("Could not initialize MQTT client (non-fatal): %s", exc)

    def stop(self) -> None:
        if self._client and self._running:
            try:
                self._client.loop_stop()
                self._client.disconnect()
            except Exception:
                pass
            self._running = False

    def _on_connect(self, client: mqtt.Client, _userdata, _flags, reason_code, _properties=None):
        if reason_code == 0:
            client.subscribe(settings.MQTT_TOPIC_PREFIX, qos=1)
            logger.info("Connected to Mosquitto broker and subscribed to %s", settings.MQTT_TOPIC_PREFIX)
        else:
            logger.warning("MQTT connection returned reason code: %s", reason_code)

    def _on_disconnect(self, _client, _userdata, _disconnect_flags, reason_code, _properties=None):
        logger.info("MQTT disconnected (%s)", reason_code)

    def _on_message(self, _client: mqtt.Client, _userdata, msg: mqtt.MQTTMessage) -> None:
        try:
            payload_str = msg.payload.decode("utf-8")
            raw_json = json.loads(payload_str)
            if not isinstance(raw_json, dict):
                return

            normalized = WokwiAdapter.normalize_payload(raw_json, topic=msg.topic)
            if not normalized.readings:
                return

            db = SessionLocal()
            try:
                service = IoTService(db)
                events = service.ingest_normalized_telemetry(normalized)
                if self._loop and events:
                    for evt_type, evt_data in events:
                        asyncio.run_coroutine_threadsafe(
                            service.publish_ws_event(evt_type, evt_data),
                            self._loop,
                        )
            finally:
                db.close()
        except Exception as exc:
            logger.error("Error processing MQTT telemetry message on %s: %s", msg.topic, exc)


mqtt_subscriber = MQTTTelemetrySubscriber()
