from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from auth.schemas import Credentials, Token, UserOut
from auth.security import (
    create_token,
    current_user,
    enforce_login_rate_limit,
    hash_password,
    verify_password,
)
from database.db import get_db
from database.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=Token, status_code=201)
def register(body: Credentials, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409, "Email already registered")
    user = User(email=email, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    return Token(access_token=create_token(user.id))


@router.post("/login", response_model=Token)
def login(body: Credentials, request: Request, db: Session = Depends(get_db)):
    enforce_login_rate_limit(request)
    user = db.query(User).filter_by(email=body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return Token(access_token=create_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return UserOut(id=user.id, email=user.email)
