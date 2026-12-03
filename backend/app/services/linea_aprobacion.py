"""Piezas comunes de la línea de aprobación electrónica (SOPs y descriptores de puesto)."""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.seguridad import verificar_password
from app.models.usuarios import Usuario
from app.services.fechas import fecha_cr


def verificar_clave(usuario: Usuario, password: str | None) -> None:
    """La firma electrónica exige volver a escribir la contraseña: así queda claro que firmó
    la persona y no alguien con la sesión abierta.
    Responde 403 y no 401: la sesión sigue válida, y un 401 haría que la app la cierre."""
    if not password or not verificar_password(password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Contraseña incorrecta. Para firmar, escribí tu contraseña de Ops "
                   "(si no tenés una, pedile al administrador tu link de acceso).",
        )


async def filas_firmas(db: AsyncSession, firmantes: list, firmas: list) -> list[tuple]:
    """Filas (rol, nombre, firma, fecha) de la tabla de firmas, en el orden de la línea.
    Lo que ya firmó la persona se marca como firma electrónica con fecha y hora."""
    if not firmantes:
        return []
    ids = {f.usuario_id for f in firmantes}
    nombres = {
        u.id: u.nombre
        for u in (await db.execute(select(Usuario).where(Usuario.id.in_(ids)))).scalars()
    }
    por_usuario = {fi.usuario_id: fi for fi in firmas}
    filas = []
    for f in sorted(firmantes, key=lambda x: (x.orden, str(x.usuario_id))):
        fi = por_usuario.get(f.usuario_id)
        filas.append((
            f.rol_firma or "Firmante",
            nombres.get(f.usuario_id, ""),
            "Firmado electrónicamente" if fi else "",
            fecha_cr(fi.fecha_hora) if fi else "",
        ))
    return filas
