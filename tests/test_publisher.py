# The Pi publisher, tested with fake sensors (no Pi needed).

from hardware.publisher import build_reading


class StubSensors:
    def __init__(self, dry, temperature=20.5, humidity=50.0, light=True):
        self.dry, self.values, self.light, self.led = dry, (temperature, humidity), light, None

    def soil_dry(self):
        return self.dry

    def temperature_humidity(self):
        return self.values

    def is_light(self):
        return self.light

    def set_led(self, on):
        self.led = on


def test_dry_soil_turns_the_led_on():
    sensors = StubSensors(dry=True)
    reading = build_reading(sensors, "pi-01")
    assert sensors.led is True
    assert reading["soil"] == "dry" and reading["led"] == "on"


def test_wet_soil_turns_the_led_off():
    sensors = StubSensors(dry=False, light=False)
    reading = build_reading(sensors, "pi-01")
    assert sensors.led is False
    assert reading == {**reading, "soil": "wet", "led": "off", "light": "dark", "device": "pi-01"}


def test_failed_dht_read_sends_null():
    reading = build_reading(StubSensors(dry=False, temperature=None, humidity=None), "pi-01")
    assert reading["temperature"] is None and reading["humidity"] is None


def test_publisher_message_is_accepted_by_the_app(client):
    import json
    from app.services.mqtt_listener import parse_message
    from hardware.sensors import FakeSensors

    for _ in range(20):
        reading = build_reading(FakeSensors(), "pi-01")
        assert parse_message("plant/pi-01/readings", json.dumps(reading).encode()) is not None
