"""Invitaciones de acceso por link: el admin genera un link de un solo uso y el usuario
define su propia contraseña al abrirlo (mismo mecanismo que BTM)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import PKMixin, TimestampMixin


class InvitacionAcceso(Base, PKMixin, TimestampMixin):
    __tablename__ = "invitaciones_acceso"

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=False, index=True
    )
    # Solo se guarda el SHA-256 del token: el link en claro se muestra una única vez al
    # generarlo y no se puede reconstruir desde la base.
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    creada_por: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=True
    )
