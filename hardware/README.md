# Hardware code (Raspberry Pi 5)

| File | What it does |
|---|---|
| `sensors.py` | Reads the soil sensor, DHT22 and phototransistor, and switches the red LED. `FakeSensors` gives made-up values for testing without a Pi |
| `publisher.py` | Every minute: reads the sensors, turns the LED on if the soil is dry, publishes one JSON reading to `plant/<device>/readings` over MQTT with TLS |
| `.env.example` | The settings the publisher needs. Copy it to `hardware/.env` |
| `requirements-pi.txt` | Python packages for the Pi |

Wiring: [docs/hardware.md](../docs/hardware.md).

## Set up on the Pi

```
cd ~/smart-plant-monitor
python3 -m venv .venv
.venv/bin/pip install -r hardware/requirements-pi.txt
cp hardware/.env.example hardware/.env
nano hardware/.env          # broker address, pi-01 password
chmod 600 hardware/.env
```

## Run

```
.venv/bin/python -m hardware.publisher --once    # one reading, to test
.venv/bin/python -m hardware.publisher           # keeps running
```

## Message format

```json
{"device": "pi-01", "soil": "dry", "temperature": 21.4, "humidity": 55.0,
 "light": "light", "led": "on", "time": "2026-12-03T14:05:00+00:00"}
```

`temperature` and `humidity` are `null` if the DHT22 could not be read
that minute. The app checks every message and ignores anything that does
not match this format.
