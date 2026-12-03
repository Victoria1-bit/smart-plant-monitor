# Receives readings from the Pi over MQTT and saves them.
#
# The Pi publishes one JSON message a minute to plant/<device>/readings.
# Every message is checked before it is saved: a message that is not
# valid JSON, has the wrong fields or impossible values is ignored.

import json
import logging
import re
import ssl

import paho.mqtt.client as mqtt
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.database import SessionLocal
from app.services.readings import save_reading

logger = logging.getLogger(__name__)

TOPIC_PATTERN = re.compile(r"^plant/([A-Za-z0-9_-]{1,32})/readings$")
MAX_MESSAGE_BYTES = 1024


class ReadingMessage(BaseModel):
    # Extra fields are refused, so nothing unexpected is saved
    model_config = ConfigDict(extra="forbid")

    device: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    soil: str = Field(pattern=r"^(dry|wet)$")
    temperature: float | None = Field(default=None, ge=-20, le=60)
    humidity: float | None = Field(default=None, ge=0, le=100)
    light: str | None = Field(default=None, pattern=r"^(light|dark)$")
    led: str | None = Field(default=None, pattern=r"^(on|off)$")
    time: str | None = Field(default=None, max_length=40)


def parse_message(topic, payload: bytes):
    # Returns a checked ReadingMessage, or None if the message is not valid
    match = TOPIC_PATTERN.match(topic)
    if not match or len(payload) > MAX_MESSAGE_BYTES:
        return None
    try:
        message = ReadingMessage.model_validate(json.loads(payload.decode("utf-8")))
    except (UnicodeDecodeError, json.JSONDecodeError, ValidationError):
        return None
    # The device in the message must be the one in the topic
    if message.device != match.group(1):
        return None
    return message


def save_message(db, message: ReadingMessage):
    return save_reading(
        db,
        device_id=message.device,
        soil_dry=message.soil == "dry",
        temperature=message.temperature,
        humidity=message.humidity,
        light=None if message.light is None else message.light == "light",
        led_on=None if message.led is None else message.led == "on",
        simulated=False,
    )


def on_message(client, userdata, msg):
    if msg.retain:
        return
    message = parse_message(msg.topic, msg.payload)
    if message is None:
        logger.warning("Ignored an invalid MQTT message")
        return
    with SessionLocal() as db:
        save_message(db, message)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        logger.error("MQTT broker refused the connection")
        return
    client.subscribe(userdata["topic"], qos=1)
    logger.info("Listening for plant readings")


def start(settings):
    # Connects in the background and keeps reconnecting if the broker restarts
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                         client_id="plant-server", userdata={"topic": settings.mqtt_topic})
    if settings.mqtt_username:
        client.username_pw_set(settings.mqtt_username, settings.mqtt_password.get_secret_value())
    if settings.mqtt_tls:
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect_async(settings.mqtt_broker, settings.mqtt_port, keepalive=60)
    client.loop_start()
    return client


def stop(client):
    client.disconnect()
    client.loop_stop()
