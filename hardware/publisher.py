# Runs on the Raspberry Pi 5. Every minute it reads the sensors, turns the
# red LED on if the soil is dry, and publishes one reading over MQTT with TLS.
#
#   python -m hardware.publisher          real sensors, runs until stopped
#   python -m hardware.publisher --fake   made-up values (testing on a laptop)
#   python -m hardware.publisher --once   one reading, then stop
#
# Settings come from hardware/.env (see hardware/.env.example). The MQTT
# password is never written in the code.

import argparse
import json
import logging
import os
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger("publisher")


def build_reading(sensors, device):
    # Read everything once, switch the LED, and return the message to send
    soil_dry = sensors.soil_dry()
    sensors.set_led(soil_dry)       # the warning works even with no internet
    temperature, humidity = sensors.temperature_humidity()
    return {
        "device": device,
        "soil": "dry" if soil_dry else "wet",
        "temperature": temperature,
        "humidity": humidity,
        "light": "light" if sensors.is_light() else "dark",
        "led": "on" if soil_dry else "off",
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def load_config():
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).with_name(".env"))
    config = {
        "host": os.getenv("MQTT_HOST", "localhost"),
        "port": int(os.getenv("MQTT_PORT", "8883")),
        "username": os.getenv("MQTT_USERNAME", ""),
        "password": os.getenv("MQTT_PASSWORD", ""),
        "tls": os.getenv("MQTT_TLS", "true").lower() == "true",
        "device": os.getenv("DEVICE_ID", "pi-01"),
        "interval": int(os.getenv("READING_INTERVAL", "60")),
    }
    if config["tls"] and config["port"] == 1883:
        logger.warning("TLS is on but the port is 1883; the TLS port is usually 8883")
    return config


def connect(config):
    import paho.mqtt.client as mqtt

    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                         client_id=f"plant-{config['device']}")
    if config["username"]:
        client.username_pw_set(config["username"], config["password"])
    if config["tls"]:
        # Checks the broker's certificate against the system's trusted CAs,
        # so readings can't be sent to a fake server
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED, tls_version=ssl.PROTOCOL_TLS_CLIENT)
    client.connect_async(config["host"], config["port"], keepalive=60)
    client.loop_start()             # reconnects by itself if the connection drops
    return client


def wait_until_connected(client, seconds=15):
    # Give the first connection a moment before sending
    for _ in range(seconds * 10):
        if client.is_connected():
            return True
        time.sleep(0.1)
    logger.warning("Not connected to the broker yet; readings are kept and sent once it connects")
    return False


def main():
    parser = argparse.ArgumentParser(description="Publish plant readings over MQTT")
    parser.add_argument("--fake", action="store_true", help="use made-up sensor values")
    parser.add_argument("--once", action="store_true", help="send one reading and stop")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    from hardware.sensors import FakeSensors, PiSensors

    config = load_config()
    sensors = FakeSensors() if args.fake else PiSensors()
    client = connect(config)
    topic = f"plant/{config['device']}/readings"
    wait_until_connected(client)

    try:
        while True:
            reading = build_reading(sensors, config["device"])
            info = client.publish(topic, json.dumps(reading), qos=1)
            if args.once and client.is_connected():
                info.wait_for_publish(timeout=10)
            logger.info("sent %s", reading)
            if args.once:
                break
            time.sleep(config["interval"])
    except KeyboardInterrupt:
        pass
    finally:
        sensors.close()
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
