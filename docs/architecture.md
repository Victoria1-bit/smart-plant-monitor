# System Architecture

The Smart Plant Monitor watches one plant. A Raspberry Pi 5 reads four
things about the plant, sends them over MQTT to a FastAPI web app on AWS, and
the app saves them in a MySQL database and shows them on a dashboard that
needs a login. A red LED next to the plant comes on when the soil is dry.

There is no pump. The system monitors the plant and warns the owner; the
owner waters it.

## Diagram

```mermaid
flowchart LR
    subgraph Home["Home: next to the plant"]
        Soil[Soil moisture sensor<br/>Dry / Wet] --> Pi
        DHT[DHT22<br/>temperature + humidity] --> Pi
        Light[Phototransistor<br/>Light / Dark] --> Pi
        Pi[Raspberry Pi 5<br/>publisher.py] --> LED[Red LED<br/>on when dry]
    end

    subgraph AWS["AWS EC2 server (encrypted disk)"]
        Broker[Mosquitto<br/>MQTT broker]
        Nginx[Nginx<br/>HTTPS reverse proxy]
        App[FastAPI app<br/>Uvicorn]
        DB[(MySQL)]
        Broker -- "localhost, password" --> App
        Nginx -- "localhost:8000" --> App
        App -- "localhost:3306, limited user" --> DB
    end

    Pi -- "MQTT over TLS, port 8883<br/>username + password<br/>topic: plant/pi-01/readings" --> Broker
    Browser[Owner's browser] -- "HTTPS, port 443<br/>login required" --> Nginx
```

Text version:

```
 Soil sensor ─┐
 DHT22 ───────┼─> Raspberry Pi 5 ──> red LED (on when the soil is dry)
 Light ───────┘        │
                       │ MQTT over TLS (8883), device username + password
                       v
 ┌────────────── AWS EC2 (encrypted EBS disk) ──────────────────┐
 │  Mosquitto ──localhost──> FastAPI app <──localhost── Nginx    │
 │                               │                       ^      │
 │                               v                       │      │
 │                         MySQL (127.0.0.1 only)         │      │
 └───────────────────────────────────────────────────────│──────┘
                                                          │ HTTPS (443)
                                                   Owner's browser
```

## The parts

| Part | Where it runs | Job |
|---|---|---|
| Soil sensor, DHT22, phototransistor, LED | Breadboard on the Pi | Measure the plant; warn when the soil is dry. Wiring: [hardware.md](hardware.md) and the [Fritzing sketch](fritzing/) |
| `publisher.py` | Raspberry Pi 5 | Reads the sensors every minute, switches the LED, publishes one reading |
| Mosquitto | AWS EC2 | MQTT broker. Only accepts TLS from outside and only lets each user use its own topics |
| FastAPI app | AWS EC2 | Subscribes to readings, saves them, serves the dashboard and the API |
| Nginx | AWS EC2 | The only web-facing program. Handles HTTPS and passes requests to the app |
| MySQL | AWS EC2 | Stores readings, settings and user accounts |

## How a reading moves through the system

1. **Sensors → Pi.** The soil sensor and the phototransistor are wired
   straight to GPIO pins and read as HIGH or LOW (there is no ADC):
   soil HIGH = Dry, LOW = Wet; light HIGH = Light, LOW = Dark. The DHT22
   sends temperature and humidity as digital data on GPIO4.
2. **Pi → LED.** If the soil is Dry, the Pi turns the LED on straight away,
   so the warning works even if the internet is down.
3. **Pi → broker.** The Pi publishes one JSON message to
   `plant/pi-01/readings` over MQTT with TLS on port 8883:

   ```json
   {"device": "pi-01", "soil": "dry", "temperature": 21.4, "humidity": 55.0,
    "light": "light", "led": "on", "time": "2026-12-02T14:05:00+00:00"}
   ```

4. **Broker → app.** The FastAPI app is subscribed to `plant/+/readings`
   (`app/services/mqtt_listener.py`). It checks the message (right topic,
   right fields only, sensible values, device matches the topic) and saves it.
5. **App → database.** The reading is stored in the `reading` table.
6. **Database → browser.** When the owner signs in, the dashboard shows the
   latest reading and the history page shows earlier ones.

## MQTT topics

| Topic | Who publishes | Who subscribes |
|---|---|---|
| `plant/pi-01/readings` | the Pi (user `pi-01`) | the app (user `plant-server`) |

Each user can only use the topics in the broker's access-control list
([deploy/mosquitto/acl](../deploy/mosquitto/acl)). The Pi can publish to its
own topic but cannot read anything; the app can read readings but cannot
publish them.

## Security summary

Full details: [security.md](security.md).

| Where data is | How it is protected |
|---|---|
| Browser ↔ Nginx (in transit) | HTTPS with a Let's Encrypt certificate; HTTP redirects to HTTPS |
| Pi ↔ Mosquitto (in transit) | MQTT over TLS on 8883; the Pi checks the server's certificate |
| Inside the server (in transit) | App, database and broker only talk over localhost; their ports are closed to the internet |
| Database and files (at rest) | EC2 disk is an encrypted EBS volume; passwords stored as Argon2 hashes |
| Secrets (at rest) | In `.env` files readable only by their owner; never committed to Git |

## Status

| Part | Status |
|---|---|
| FastAPI app, database, sign in | Working locally (SQLite); simulation can be switched off |
| MQTT: publisher on the Pi, listener in the app | Written and tested end to end with a local broker and fake sensors |
| Fritzing sketch | Done: [docs/fritzing](fritzing/) |
| Hardware | To be built and tested on the Pi (`python -m hardware.publisher --once`) |
| AWS, domain, HTTPS, Mosquitto, MySQL | Config files ready in [deploy/](../deploy/); steps in [deployment.md](deployment.md) |
