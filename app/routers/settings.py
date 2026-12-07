from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SettingResponse, SettingUpdate
from app.services.auth import require_user
from app.services.readings import get_levels

router = APIRouter(
    prefix="/api/settings",
    tags=["settings"],
    dependencies=[Depends(require_user)],
)


@router.get("", response_model=SettingResponse)
def read_settings(db: Annotated[Session, Depends(get_db)]):
    return get_levels(db)


@router.put("", response_model=SettingResponse)
def update_settings(new_levels: SettingUpdate, db: Annotated[Session, Depends(get_db)]):
    if new_levels.min_temperature >= new_levels.max_temperature:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="The lowest temperature must be below the highest.")

    levels = get_levels(db)
    levels.min_temperature = new_levels.min_temperature
    levels.max_temperature = new_levels.max_temperature
    db.commit()
    db.refresh(levels)
    return levels
