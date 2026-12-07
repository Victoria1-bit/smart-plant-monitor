# Saving and loading plant readings.

import random
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Reading, Setting

READING_INTERVAL = 60          # seconds between readings (the Pi sends one a minute)
SENSOR_TIMEOUT = 3 * 60        # no real reading for 3 minutes = sensor offline


def get_levels(db: Session):
    # The temperature range is kept in one row. Make it the first time.
    result = db.execute(select(Setting).where(Setting.setting_id == 1))
    levels = result.scalars().first()
    if levels is None:
        levels = Setting(setting_id=1, min_temperature=15, max_temperature=28)
        db.add(levels)
        db.commit()
    return levels


def temperature_status(temperature, levels: Setting):
    if temperature is None:
        return "No reading"
    if temperature < levels.min_temperature:
        return "Too cold"
    if temperature > levels.max_temperature:
        return "Too hot"
    return "OK"


def reading_to_dict(reading: Reading, levels: Setting):
    # The format the pages expect
    return {
        "time": reading.recorded_at.strftime("%H:%M:%S"),
        "timestamp": reading.recorded_at.isoformat(timespec="seconds"),
        "device": reading.device_id,
        "soil": "Dry" if reading.soil_dry else "Wet",
        "temperature": reading.temperature,
        "temperature_status": temperature_status(reading.temperature, levels),
        "humidity": reading.humidity,
        "light": None if reading.light is None else ("Light" if reading.light else "Dark"),
        "led": "On" if reading.led_on else "Off",
        "simulated": reading.simulated,
    }


def save_reading(db: Session, *, soil_dry, temperature=None, humidity=None, light=None,
                 led_on=None, device_id="pi-01", simulated=False, when=None):
    reading = Reading(
        device_id=device_id,
        soil_dry=soil_dry,
        temperature=temperature,
        humidity=humidity,
        light=light,
        # If the Pi did not say, the LED follows the soil
        led_on=soil_dry if led_on is None else led_on,
        simulated=simulated,
        recorded_at=when or datetime.now(),
    )
    db.add(reading)
    db.commit()
    return reading


def newest_reading(db: Session, real_only=False):
    query = select(Reading)
    if real_only:
        query = query.where(Reading.simulated.is_(False))
    result = db.execute(query.order_by(Reading.recorded_at.desc()).limit(1))
    return result.scalars().first()


def sensor_connected(db: Session):
    # True if a real reading arrived from the Pi in the last few minutes
    last = newest_reading(db, real_only=True)
    return last is not None and (datetime.now() - last.recorded_at).total_seconds() <= SENSOR_TIMEOUT


def recent_readings(db: Session, limit=10):
    result = db.execute(select(Reading).order_by(Reading.recorded_at.desc()).limit(limit))
    return result.scalars().all()


def readings_since(db: Session, hours):
    cutoff = datetime.now() - timedelta(hours=hours)
    result = db.execute(
        select(Reading).where(Reading.recorded_at >= cutoff).order_by(Reading.recorded_at.desc())
    )
    return result.scalars().all()


# SIMULATED readings, only used while working on the app without the Pi
# (SIMULATE_READINGS=true). Every one is saved with simulated = True.
# On the live server they are switched off and only real readings appear.

def simulated_values(last=None):
    temperature = 21.0 if last is None or last.temperature is None else last.temperature
    humidity = 55.0 if last is None or last.humidity is None else last.humidity
    hour = datetime.now().hour
    return {
        "soil_dry": random.random() < 0.3,
        "temperature": round(max(10, min(32, temperature + random.uniform(-0.3, 0.3))), 1),
        "humidity": round(max(30, min(80, humidity + random.uniform(-1, 1))), 1),
        "light": 7 <= hour < 19,
    }


def take_simulated_reading(db: Session):
    return save_reading(db, simulated=True, **simulated_values(newest_reading(db)))


def latest_reading(db: Session, simulate=False):
    # Pages check often. Only make a simulated reading once a minute,
    # and only when simulation is switched on.
    last = newest_reading(db)
    stale = last is None or (datetime.now() - last.recorded_at).total_seconds() >= READING_INTERVAL
    if simulate and stale and not sensor_connected(db):
        return take_simulated_reading(db)
    return last


def add_simulated_history(db: Session, days=7):
    # Fill an empty database with one reading per hour for the last few days
    if newest_reading(db) is not None:
        return

    now = datetime.now()
    temperature, humidity, dry_hours = 20.0, 55.0, 0
    for hours_ago in range(days * 24, 0, -1):
        when = now - timedelta(hours=hours_ago)
        temperature = round(18 + 4 * (1 if 9 <= when.hour <= 18 else 0) + random.uniform(-1, 1), 1)
        humidity = round(max(35, min(75, humidity + random.uniform(-2, 2))), 1)
        dry_hours = 0 if dry_hours > 30 else dry_hours + 1     # watered by hand every day or so
        soil_dry = dry_hours > 22
        db.add(Reading(device_id="pi-01", soil_dry=soil_dry, temperature=temperature, humidity=humidity,
                       light=7 <= when.hour < 19, led_on=soil_dry, simulated=True, recorded_at=when))
    db.commit()
