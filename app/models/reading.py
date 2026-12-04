from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Reading(Base):
    # One row for every reading the Pi sends (one a minute)
    __tablename__ = "reading"

    reading_id: Mapped[int] = mapped_column("readingID", Integer, primary_key=True)
    device_id: Mapped[str] = mapped_column("deviceID", String(32), nullable=False, default="pi-01")
    # The soil sensor only says dry or wet (no ADC), so this is True or False
    soil_dry: Mapped[bool] = mapped_column("soilDry", Boolean, nullable=False)
    # DHT22. Empty if the sensor could not be read that minute.
    temperature: Mapped[float | None] = mapped_column(Float, nullable=True)
    humidity: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Phototransistor: True = light, False = dark
    light: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    # Whether the red LED on the Pi was on
    led_on: Mapped[bool] = mapped_column("ledOn", Boolean, nullable=False, default=False)
    simulated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    recorded_at: Mapped[datetime] = mapped_column("recordedAt", DateTime, nullable=False, index=True)
