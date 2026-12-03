from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.auth import require_user
from app.services.readings import get_levels

router = APIRouter(
    prefix="/api/settings",
    tags=["settings"],
    dependencies=[Depends(require_user)],
)


class Levels(BaseModel):
    min_temperature: int = Field(ge=0, le=30)
    max_temperature: int = Field(ge=10, le=45)


def as_dict(levels):
    return {"min_temperature": levels.min_temperature, "max_temperature": levels.max_temperature}


@router.get("")
def read_settings(db: Session = Depends(get_db)):
    return as_dict(get_levels(db))


@router.put("")
def update_settings(new_levels: Levels, db: Session = Depends(get_db)):
    if new_levels.min_temperature >= new_levels.max_temperature:
        raise HTTPException(400, "The lowest temperature must be below the highest.")

    levels = get_levels(db)
    levels.min_temperature = new_levels.min_temperature
    levels.max_temperature = new_levels.max_temperature
    db.commit()
    return as_dict(levels)
