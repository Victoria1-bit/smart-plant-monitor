from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Setting(Base):
    # One row only (settingID 1): the temperature range the plant likes
    __tablename__ = "setting"

    setting_id: Mapped[int] = mapped_column("settingID", Integer, primary_key=True)
    min_temperature: Mapped[int] = mapped_column("minTemperature", Integer, nullable=False, default=15)
    max_temperature: Mapped[int] = mapped_column("maxTemperature", Integer, nullable=False, default=28)
