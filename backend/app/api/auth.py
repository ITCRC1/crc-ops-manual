"""Endpoints de autenticación: login, refresh, perfil y links de acceso (§4, §14)."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import UsuarioActual, get_current_user
from app.core.db import get_db
from app.core.rate_limit import limite_invitacion, limite_login
from app.core.seguridad import (
    crear_access_token,
    crear_refresh_token,
    decodificar_token,
    hash_password,
    hash_token_invitacion,
    verificar_password,
)
from app.models.invitacion import InvitacionAcceso
from app.models.usuarios import Usuario
from app.schemas.auth import (
    AceptarInvitacionRequest,
    InvitacionInfo,
    LoginRequest,
    RefreshRequest,
    RolOut,
    TokenResponse,
    UsuarioOut,
)
from app.services.auditoria import auditar

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(limite_login)])
async def login(datos: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    # Case-insensitive: el correo puede haberse cargado con otra capitalización.
    usuario = (
        await db.execute(
            select(Usuario).where(func.lower(Usuario.email) == datos.email.strip().lower())
        )
    ).scalar_one_or_none()
    # Mensaje genérico para no filtrar si el email existe.
    credenciales_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas"
    )
    if not usuario or not usuario.activo:
        raise credenciales_invalidas
    if not verificar_password(datos.password, usuario.password_hash):
        raise credenciales_invalidas
    return TokenResponse(
        access_token=crear_access_token(str(usuario.id)),
        refresh_token=crear_refresh_token(str(usuario.id)),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(datos: RefreshRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    invalido = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido"
    )
    payload = decodificar_token(datos.refresh_token, "refresh")
    if not payload:
        raise invalido
    try:
        uid = uuid.UUID(payload["sub"])
    except (KeyError, ValueError):
        raise invalido
    usuario = (await db.execute(select(Usuario).where(Usuario.id == uid))).scalar_one_or_none()
    if not usuario or not usuario.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario inactivo")
    return TokenResponse(
        access_token=crear_access_token(str(usuario.id)),
        refresh_token=crear_refresh_token(str(usuario.id)),
    )


_INVITACION_INVALIDA = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Ese link de acceso no es válido o ya venció. Pedile uno nuevo al administrador.",
)


async def _invitacion_vigente(
    db: AsyncSession, token: str, *, bloquear: bool = False
) -> tuple[InvitacionAcceso, Usuario]:
    """Resuelve un token a su invitación + usuario; 404 genérico si no existe, ya se usó,
    venció o el usuario está inactivo (no se distingue el motivo hacia afuera)."""
    q = select(InvitacionAcceso).where(
        InvitacionAcceso.token_hash == hash_token_invitacion(token)
    )
    if bloquear:
        q = q.with_for_update()
    inv = (await db.execute(q)).scalar_one_or_none()
    if not inv or inv.usada_en is not None or inv.expira_en <= datetime.now(UTC):
        raise _INVITACION_INVALIDA
    usuario = (
        await db.execute(select(Usuario).where(Usuario.id == inv.usuario_id))
    ).scalar_one_or_none()
    if not usuario or not usuario.activo:
        raise _INVITACION_INVALIDA
    return inv, usuario


@router.get(
    "/invitacion/{token}",
    response_model=InvitacionInfo,
    dependencies=[Depends(limite_invitacion)],
)
async def ver_invitacion(token: str, db: AsyncSession = Depends(get_db)) -> InvitacionInfo:
    """Público: valida el link y devuelve a nombre de quién está."""
    _, usuario = await _invitacion_vigente(db, token)
    return InvitacionInfo(nombre=usuario.nombre, email=usuario.email)


@router.post(
    "/aceptar-invitacion",
    response_model=TokenResponse,
    dependencies=[Depends(limite_invitacion)],
)
async def aceptar_invitacion(
    datos: AceptarInvitacionRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """Público: el usuario define su contraseña con un link vigente y queda con sesión
    iniciada. El link es de un solo uso."""
    inv, usuario = await _invitacion_vigente(db, datos.token, bloquear=True)
    usuario.password_hash = hash_password(datos.password)
    inv.usada_en = datetime.now(UTC)
    auditar(
        db, usuario.id, "usuario", usuario.id, "aceptar_invitacion", None,
        request.client.host if request.client else None,
    )
    await db.commit()
    return TokenResponse(
        access_token=crear_access_token(str(usuario.id)),
        refresh_token=crear_refresh_token(str(usuario.id)),
    )


@router.get("/me", response_model=UsuarioOut)
async def me(actual: UsuarioActual = Depends(get_current_user)) -> UsuarioOut:
    return UsuarioOut(
        id=actual.usuario.id,
        nombre=actual.usuario.nombre,
        email=actual.usuario.email,
        nivel_jerarquico=actual.usuario.nivel_jerarquico,
        activo=actual.usuario.activo,
        roles=[RolOut(rol=r.rol.value, propiedad_id=r.propiedad_id) for r in actual.roles],
    )
