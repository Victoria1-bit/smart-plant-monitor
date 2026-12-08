# Smart Plant Monitor

A Raspberry Pi 5 system that watches a plant: it checks whether the soil
is dry or wet, the air temperature and humidity, and whether the plant
has light. It shows them on a web page and turns on a red light when the
soil is dry.

Repository: https://github.com/Victoria1-bit/smart-plant-monitor

## Concept

Plants are often watered too much or too little. A capacitive soil
sensor in the pot, a DHT22 temperature and humidity sensor and a
phototransistor are read by a Raspberry Pi 5. Every minute the Pi sends
a reading over MQTT (with TLS) to a FastAPI web app, which saves it in a
database and shows it on a dashboard that needs a login. When the soil is
dry, a red LED next to the plant comes on. The app is hosted on AWS with
a custom HTTPS domain. There is no pump: the system warns, the owner
waters.

## Objectives

1. Read soil Dry/Wet, temperature, humidity and light on a Raspberry Pi 5.
2. Turn on a red LED when the soil is dry.
3. Send readings from the Pi to the app using MQTT over TLS.
4. Save readings in a MySQL database.
5. Show the readings on a FastAPI dashboard behind a login.
6. Warn when the temperature is outside the plant's range (set in Settings).
7. Deploy the app on AWS with HTTPS and a custom domain.

## Hardware

Raspberry Pi 5, capacitive soil moisture sensor (read as Dry/Wet, no
ADC), DHT22, phototransistor, red LED, 220 Ω and 10 kΩ resistors,
breadboard and wires.

The full component list and wiring plan are in [docs/hardware.md](docs/hardware.md).
The system diagram is in [docs/architecture.md](docs/architecture.md).

## Files

```
app/
  main.py            Starts the app, sessions and database tables
  config.py          Settings read from .env
  database.py        Database connection
  models/            Tables: user, reading, setting
  routers/           Pages, readings, settings and sign in routes
  services/          Readings (with the simulator), MQTT listener, passwords
  create_dev_user.py Makes one account for local use
  templates/         One HTML page each, sharing base.html
  static/            Stylesheet, font, and one JavaScript file per page
hardware/
  sensors.py         Reads the sensors and switches the LED on the Pi
  publisher.py       Sends one reading a minute over MQTT with TLS
  README.md          How to set up and run it on the Pi
tests/               Database, sign in, MQTT and publisher tests
deploy/              Server config files (Nginx, systemd, Mosquitto, MySQL)
database_setup.sql   Tables for MySQL
docs/                Architecture and hardware
```

## Running the app

First time:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set `SECRET_KEY` to a long random value. The file shows
how to make one. `DATABASE_URL` is set to a SQLite file, which needs
nothing else installed. For MySQL, use the second example in the file.

Then:

```
source .venv/bin/activate
fastapi dev app/main.py
```

Open http://127.0.0.1:8000, create an account and sign in.
The API is listed at http://127.0.0.1:8000/docs.

To run the tests:

```
pip install -r requirements-dev.txt
python -m pytest tests
```

## Pages

| Page | What it does |
|---|---|
| `/` | Latest soil, temperature, humidity and light; the red LED; sensor online/offline; 24 hour charts |
| `/history` | Charts and table by time range, filter by Dry/Wet, CSV download |
| `/settings` | The plant's comfortable temperature range (too cold / too hot) |
| `/login` | Sign in |
| `/register` | Create an account |

The first three pages send you to `/login` until you sign in.

## API

| Route | What it does |
|---|---|
| `POST /api/auth/register` | Create an account and sign in |
| `POST /api/auth/login` | Sign in |
| `POST /api/auth/logout` | Sign out |
| `GET /api/auth/me` | The signed-in user |
| `GET /api/status` | Latest reading, whether the Pi is online, and settings |
| `GET /api/reading` | The latest reading |
| `GET /api/readings` | Latest readings, or `?hours=24` for a time range |
| `GET`, `PUT /api/settings` | Read or change the settings |

Every route except register and login needs a signed-in user.

## Database

Readings, settings and accounts are saved in a database, so they are
still there after the app restarts.

| Table | What it holds |
|---|---|
| `user` | Name, email and password hash (Argon2). Passwords are never stored |
| `reading` | Device, soil dry/wet, temperature, humidity, light, LED, time, and whether it was simulated |
| `setting` | One row with the comfortable temperature range |

The app makes the tables when it starts. `database_setup.sql` makes the
same tables by hand on MySQL. Too cold / too hot is worked out from the
saved range each time, so changing the range updates old readings too.

Real readings arrive from the Pi over MQTT (`app/services/mqtt_listener.py`).
For working without the Pi, `SIMULATE_READINGS=true` adds made-up readings,
saved with `simulated` set to true and marked "(sim)" on the pages. On
the live server it is set to false, so only real readings are shown.

The look follows MyControl: the same palette, Space Grotesk font, line
icon style and bottom navigation on phones. The folders follow MyControl too.

## Progress

Done:
- FastAPI app and web pages: dashboard, history, settings, sign in and create account
- Database for readings, settings and accounts
- Sign in, sign out and accounts with hashed passwords
- Publisher for the Pi (soil, DHT22, light, LED) and MQTT listener in the app, tested end to end with a local broker
- Every MQTT message checked before it is saved
- Tests for the database, sign in, MQTT messages and the publisher
- Fritzing diagram, wiring, architecture and security documents
- Server config files and AWS deployment guide

Not done yet:
- Building the circuit and testing it on the Pi
- AWS deployment (HTTPS, Mosquitto with TLS, MySQL)
