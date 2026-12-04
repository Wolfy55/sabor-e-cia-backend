from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    ACCESS_TOKEN_MINUTES,
    create_access_token,
    get_current_owner,
    verify_password,
)
from app.db.database import get_db
from app.models.owner import OwnerAccount
from app.schemas.auth import AccessTokenResponse, OwnerLogin, OwnerProfile

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=AccessTokenResponse)
def login(data: OwnerLogin, db: Session = Depends(get_db)):
    owner = db.query(OwnerAccount).filter(OwnerAccount.username == data.username).first()
    if owner is None or not owner.is_active or not verify_password(data.password, owner.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AccessTokenResponse(
        access_token=create_access_token(owner.id),
        expires_in=ACCESS_TOKEN_MINUTES * 60,
        owner=OwnerProfile(id=owner.id, username=owner.username),
    )


@router.get("/me", response_model=OwnerProfile)
def get_owner_profile(owner: OwnerAccount = Depends(get_current_owner)):
    return OwnerProfile(id=owner.id, username=owner.username)
