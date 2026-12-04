import re

from pydantic import BaseModel, Field, field_validator


class OwnerLogin(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        username = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", username):
            raise ValueError("Use letras sem acento, números, ponto, hífen ou sublinhado.")
        return username


class OwnerProfile(BaseModel):
    id: int
    username: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    owner: OwnerProfile
