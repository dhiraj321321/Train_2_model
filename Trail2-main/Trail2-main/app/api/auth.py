from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import logging

from app.models.database import get_db
from app.models.schemas import UserRegister, Token, UserOut
from app.services.auth_service import register_user, authenticate_user, create_token_for_user
from app.core.security import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        user = register_user(db, data)
        token = create_token_for_user(user)
        user_out = UserOut(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            department=user.department,
            is_active=user.is_active
        )
        return Token(access_token=token, user=user_out)
    except Exception as e:
        logger.error(f"Register error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    token = create_token_for_user(user)
    user_out = UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        department=user.department,
        is_active=user.is_active
    )
    return Token(access_token=token, user=user_out)


@router.post("/login/json", response_model=Token)
def login_json(data: UserRegister, db: Session = Depends(get_db)):
    user = authenticate_user(db, data.email, data.password)
    token = create_token_for_user(user)
    user_out = UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        department=user.department,
        is_active=user.is_active
    )
    return Token(access_token=token, user=user_out)


@router.get("/me", response_model=UserOut)
def get_me(current_user=Depends(get_current_user)):
    return current_user