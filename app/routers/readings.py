from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.schemas import ReadingResponse, StatusResponse
from app.services import readings as reading_service
from app.services.auth import require_user

router = APIRouter(
    prefix="/api",
    tags=["readings"],
    dependencies=[Depends(require_user)],   # every route here needs a signed-in user
)


@router.get("/reading", response_model=ReadingResponse | None)
def get_reading(db: Annotated[Session, Depends(get_db)]):
    # The newest reading (a new simulated one only if simulation is on)
    levels = reading_service.get_levels(db)
    reading = reading_service.latest_reading(db, simulate=settings.simulate_readings)
    return None if reading is None else reading_service.reading_to_dict(reading, levels)


@router.get("/readings", response_model=list[ReadingResponse])
def get_readings(db: Annotated[Session, Depends(get_db)], hours: int | None = None, limit: int = 10):
    # Readings from the last few hours, or just the latest few
    hours = None if hours is None else max(1, min(hours, 24 * 31))
    limit = max(1, min(limit, 500))
    levels = reading_service.get_levels(db)
    if hours is None:
        found = reading_service.recent_readings(db, limit)
    else:
        found = reading_service.readings_since(db, hours)
    return [reading_service.reading_to_dict(r, levels) for r in found]


@router.get("/status", response_model=StatusResponse)
def get_status_summary(db: Annotated[Session, Depends(get_db)]):
    levels = reading_service.get_levels(db)
    reading = reading_service.latest_reading(db, simulate=settings.simulate_readings)
    return {
        "reading": None if reading is None else reading_service.reading_to_dict(reading, levels),
        "sensor_connected": reading_service.sensor_connected(db),
        "settings": levels,
    }
