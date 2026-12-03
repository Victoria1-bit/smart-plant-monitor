# Messages from the Pi: only valid ones are saved.

import json

import pytest

GOOD = {"device": "pi-01", "soil": "dry", "temperature": 21.4, "humidity": 55.0,
        "light": "light", "led": "on", "time": "2026-12-03T14:05:00+00:00"}


def parse(topic, body):
    from app.services.mqtt_listener import parse_message
    return parse_message(topic, json.dumps(body).encode() if isinstance(body, dict) else body)


def test_valid_message_is_accepted(client):
    message = parse("plant/pi-01/readings", GOOD)
    assert message is not None
    assert message.soil == "dry"


def test_missing_temperature_is_allowed(client):
    # The DHT22 sometimes can't be read; the soil reading is still saved
    assert parse("plant/pi-01/readings", {**GOOD, "temperature": None, "humidity": None}) is not None


@pytest.mark.parametrize("change", [
    {"soil": "damp"},                 # only dry or wet
    {"temperature": 99},              # impossible temperature
    {"humidity": 150},                # humidity over 100%
    {"light": "bright"},              # only light or dark
    {"device": "pi-02"},              # does not match the topic
    {"extra": "field"},               # unexpected field
])
def test_bad_messages_are_refused(client, change):
    assert parse("plant/pi-01/readings", {**GOOD, **change}) is None


@pytest.mark.parametrize("topic", ["plant/pi-01/commands", "plant/../readings", "other/pi-01/readings"])
def test_wrong_topics_are_refused(client, topic):
    assert parse(topic, GOOD) is None


def test_non_json_and_huge_messages_are_refused(client):
    assert parse("plant/pi-01/readings", b"not json") is None
    assert parse("plant/pi-01/readings", b"{" + b" " * 2000 + b"}") is None


def test_valid_message_is_saved_and_shown(signed_in):
    from app.database import SessionLocal
    from app.services.mqtt_listener import save_message

    with SessionLocal() as db:
        save_message(db, parse("plant/pi-01/readings", GOOD))

    status = signed_in.get("/api/status").json()
    assert status["sensor_connected"] is True
    reading = status["reading"]
    assert reading["simulated"] is False
    assert reading["soil"] == "Dry"
    assert reading["temperature"] == 21.4
    assert reading["light"] == "Light"
    assert reading["led"] == "On"
