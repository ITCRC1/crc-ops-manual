"""Schemas Pydantic de autenticación."""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RolOut(BaseModel):
    rol: str
    propiedad_id: uuid.UUID | None = None


class UsuarioOut(BaseModel):
    id: uuid.UUID
    nombre: str
    email: EmailStr
    nivel_jerarquico: int
    activo: bool
    roles: list[RolOut] = []


class InvitacionInfo(BaseModel):
    """Lo mínimo que ve quien abre un link de acceso válido."""

    nombre: str
    email: EmailStr


class AceptarInvitacionRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    password: str = Field(min_length=8, max_length=200)


class InvitacionCreada(BaseModel):
    """Respuesta al generar el link. El token en claro se entrega UNA sola vez."""

    token: str
    expira_en: datetime
