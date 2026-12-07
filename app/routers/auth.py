from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import MessageResponse, UserCreate, UserLogin, UserResponse
from app.services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, request: Request, db: Annotated[Session, Depends(get_db)]):
    if auth_service.find_user_by_email(db, user.email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")

    new_user = auth_service.create_user(db, user.name, user.email, user.password)

    # Sign the new user in straight away
    request.session.clear()
    request.session["user_id"] = new_user.user_id
    return new_user


@router.post("/login", response_model=UserResponse)
def login(form: UserLogin, request: Request, db: Annotated[Session, Depends(get_db)]):
    user = auth_service.find_user_by_email(db, form.email)

    # The same message for a wrong email and a wrong password,
    # so nobody can find out which emails have accounts
    if user is None or not auth_service.check_password(form.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The email or password is incorrect.")

    request.session.clear()
    request.session["user_id"] = user.user_id
    return user


@router.post("/logout", response_model=MessageResponse)
def logout(request: Request):
    request.session.clear()
    return {"message": "Signed out."}


@router.get("/me", response_model=UserResponse)
def me(user: Annotated[User, Depends(auth_service.require_user)]):
    return user
